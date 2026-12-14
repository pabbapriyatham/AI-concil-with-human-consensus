import csv
import hashlib
import json
import time
from pathlib import Path
from unittest.mock import patch

from sqlalchemy import insert

from app.claims import extract_claims
from app.claims.normalizer import normalize_claim
from app.confidence.calibration import reliability_svg
from app.knowledge import database as db
from app.knowledge.store import Store
from app.normalization import normalize_response
from app.orchestration import ConsensusEngine, ConsensusRequest, ModelSpec
from app.orchestration.engine import cache
from app.providers import get_provider
from app.providers.base import ProviderResult
from app.schemas import uid
from app.validation import ReviewRequest, ReviewService
from backend.council import run_full_council

from .dataset import CorpusDocument, CorrectionRecord, DatasetExample, load_jsonl
from .metrics import correctness, summarize

SYSTEMS = ["A", "B", "C", "D", "E", "F"]


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest() if path else None


def _default_sibling(dataset_path, name, explicit):
    if explicit is not None:
        return Path(explicit) if explicit else None
    candidate = dataset_path.parent / name
    return candidate if candidate.exists() else None


def check_independence(examples, corpus, corrections):
    """Refuse setups where a system could read the answer key."""
    for example in examples:
        if example.evidence:
            raise ValueError(
                f"{example.id}: per-example evidence is not allowed; supply an independent corpus"
            )
    gold = {normalize_claim(c) for e in examples for c in e.expected_claims}
    for document in corpus:
        if normalize_claim(document.text) in gold:
            raise ValueError(f"Corpus document {document.id} is a verbatim copy of a gold answer")
    if {c.id for c in corrections} & {e.id for e in examples}:
        raise ValueError("Correction set and test set share example ids")
    if {normalize_claim(c.question) for c in corrections} & {normalize_claim(e.question) for e in examples}:
        raise ValueError("Correction set and test set share question text")


def build_memory(store, corrections):
    """Replay held-out reviewer decisions into validated memory, in time order."""
    service = ReviewService(store)
    for record in sorted(corrections, key=lambda r: r.order):
        item = store.create_knowledge(
            record.model_claim, provenance={"correction_id": record.id, "question": record.question}
        )
        service.review(
            item["knowledge_id"],
            ReviewRequest(
                action=record.action,
                expected_version=1,
                reviewer=record.reviewer,
                explanation=record.explanation,
                corrected_claim=record.corrected_claim if record.action == "CORRECT" else None,
            ),
        )


def _accuracy(rows):
    return sum(r["correct"] for r in rows) / len(rows) if rows else None


def _gold_included(rows):
    rows = [r for r in rows if r.get("gold_included") is not None]
    return sum(r["gold_included"] for r in rows) / len(rows) if rows else None


def _breakdown(records, key):
    groups = {}
    for record in records:
        if record.get(key) is not None:
            groups.setdefault(record[key], []).append(record)
    return {
        name: {"accuracy": _accuracy(rows), "samples": len(rows)} for name, rows in sorted(groups.items())
    }


class FixtureProvider:
    def __init__(self, example):
        self.example = example

    async def generate(self, model, messages, **kwargs):
        index = int(model[-1]) if model[-1].isdigit() else 0
        return ProviderResult(
            "fixture",
            model,
            self.example.fixture_responses[index % 3],
            uid(),
            0,
            0,
            0,
            0,
            {"mock": True, "dataset_id": self.example.id},
        )


async def evaluate(
    dataset,
    output,
    store=None,
    live=False,
    limit=None,
    consistency_repeats=2,
    corpus=None,
    corrections=None,
    memory_checkpoints=None,
):
    """Run systems A-F on the test split.

    ``corpus`` and ``corrections`` default to ``corpus.jsonl``/``corrections.jsonl`` next to
    the dataset; pass ``""`` to run without one. Evidence for D-F is retrieved from the
    corpus, never taken from the test rows, and F's memory is built only from the held-out
    correction set. ``memory_checkpoints`` lists how many corrections (in time order) F has
    seen at each point of the memory-over-time curve.
    """
    path = Path(dataset)
    examples = load_jsonl(path, DatasetExample)
    if limit:
        examples = examples[:limit]
    if not examples:
        raise ValueError("Empty evaluation dataset")
    corpus_path = _default_sibling(path, "corpus.jsonl", corpus)
    corrections_path = _default_sibling(path, "corrections.jsonl", corrections)
    documents = load_jsonl(corpus_path, CorpusDocument) if corpus_path else []
    correction_set = sorted(
        load_jsonl(corrections_path, CorrectionRecord) if corrections_path else [], key=lambda r: r.order
    )
    check_independence(examples, documents, correction_set)
    if memory_checkpoints is None:
        n = len(correction_set)
        memory_checkpoints = sorted({0, n // 3, 2 * n // 3, n})
    memory_checkpoints = sorted({min(max(0, int(k)), len(correction_set)) for k in memory_checkpoints})
    experiment_id = uid()
    tracker = store or Store("sqlite:///:memory:", initialize=True)
    if live:
        from app.orchestration.schemas import configured_models

        models = configured_models()[:3]
    else:
        models = [ModelSpec(provider="mock", model=f"fixture-{i}") for i in range(3)]

    async def run_system(example, system, memory_size, repeats):
        provider = FixtureProvider(example)
        factory = get_provider if live else lambda _, provider=provider: provider
        # Isolation prevents cross-ablation evidence or memory leakage.
        work = Store("sqlite:///:memory:", initialize=True)
        cache.entries.clear()
        start = time.perf_counter()
        relation_found, review_required, explanation, tokens, cost = False, False, 0.0, 0, 0.0
        confidence = 0.5
        result = None
        engine = request = None
        if system == "A":
            response = await factory(models[0].provider).generate(
                models[0].model, [{"role": "user", "content": example.question}]
            )
            normalized = normalize_response(response, example.id)
            prediction = [c.claim_text for c in extract_claims(normalized) if c.claim_type != "uncertain"]
            cost, tokens = response.cost, (response.input_tokens or 0) + (response.output_tokens or 0)
        elif system == "B":
            if live:
                first, second, final, _ = await run_full_council(example.question)
                cost = None  # baseline format lacks comprehensive billing metadata
            else:

                async def query_model(model, messages, example=example, **kwargs):
                    return {"content": example.fixture_responses[0]}

                async def query_parallel(model_ids, messages, example=example):
                    ranking = "evaluating different responses" in messages[-1]["content"]
                    return {
                        m: {
                            "content": "FINAL RANKING:\n1. Response A\n2. Response B\n3. Response C\n4. Response D"
                            if ranking
                            else example.fixture_responses[i % 3]
                        }
                        for i, m in enumerate(model_ids)
                    }

                with (
                    patch("backend.council.query_model", query_model),
                    patch("backend.council.query_models_parallel", query_parallel),
                ):
                    first, second, final, _ = await run_full_council(example.question)
            normalized = normalize_response(
                ProviderResult("baseline", "chairman", final["response"], uid()), example.id
            )
            prediction = [c.claim_text for c in extract_claims(normalized) if c.claim_type != "uncertain"]
        else:
            if system in {"D", "E", "F"}:
                # Evidence comes from the shared corpus through the engine's own retrieval.
                for document in documents:
                    work.add_evidence(document.to_evidence())
            if system == "F":
                build_memory(work, correction_set[:memory_size])
            strategy = "weighted" if system == "C" else "knowledge" if system == "F" else "evidence"
            request = ConsensusRequest(
                question=example.question,
                models=models,
                aggregation=strategy,
                evidence=[],
                allow_escalation=False,
                category=example.category,
                domain=example.domain,
            )
            engine = ConsensusEngine(work, provider_factory=factory, confidence_enabled=system in {"E", "F"})
            result = await engine.run(request)
            ids = set(result["synthesis"]["supporting_claim_ids"])
            prediction = [c["claim_text"] for c in result["claims"] if c["claim_id"] in ids]
            confidence = result["confidence"]["raw_confidence"]
            relation_found = any(r["relation_type"] == "CONTRADICTION" for r in result["relations"])
            review_required = result["review"]["required"]
            explanation = (
                sum(
                    bool(result.get(key))
                    for key in ["responses", "claims", "decisions", "confidence", "explanation"]
                )
                / 5
            )
            tokens = result["execution"]["input_tokens"] + result["execution"]["output_tokens"]
            cost = result["execution"]["total_cost"]
        latency = time.perf_counter() - start
        correct = correctness(prediction, example.expected_claims, example.ground_truth is None)
        pred, gold = (
            {normalize_claim(t) for t in prediction},
            {normalize_claim(t) for t in example.expected_claims},
        )
        if live:
            contradiction_expected = example.category != "ambiguous"
        else:
            # Offline the fixture answers are known: a contradiction exists iff they disagree.
            contradiction_expected = len({normalize_claim(t) for t in example.fixture_responses}) > 1
        consistency = None
        repeat_tokens, repeat_cost, repeat_latency = 0, 0.0, 0.0
        if result is not None and repeats > 1:
            repeated_sets = [pred]
            for _ in range(repeats - 1):
                repeated = await engine.run(request)
                repeat_tokens += (
                    repeated["execution"]["input_tokens"] + repeated["execution"]["output_tokens"]
                )
                repeat_latency += repeated["execution"]["latency"]
                if repeated["execution"]["total_cost"] is None:
                    repeat_cost = None
                elif repeat_cost is not None:
                    repeat_cost += repeated["execution"]["total_cost"]
                selected = set(repeated["synthesis"]["supporting_claim_ids"])
                repeated_sets.append(
                    {
                        normalize_claim(c["claim_text"])
                        for c in repeated["claims"]
                        if c["claim_id"] in selected
                    }
                )
            consistency = sum(p == pred for p in repeated_sets[1:]) / (len(repeated_sets) - 1)
        seen = {c.fact_id for c in correction_set[:memory_size] if c.fact_id}
        return {
            "example_id": example.id,
            "system": system,
            "category": example.category,
            "evidence_condition": example.evidence_condition,
            "response_pattern": example.response_pattern,
            "memory_corrections": memory_size if system == "F" else 0,
            "fact_in_corrections": bool(example.fact_id and example.fact_id in seen)
            if system == "F"
            else None,
            "prediction": sorted(pred),
            "correct": correct,
            # Lenient view: the gold claim is among the answer's claims, extra claims allowed.
            "gold_included": bool(gold) and gold <= pred if example.ground_truth is not None else None,
            "score": confidence,
            "latency": latency,
            "tokens": tokens,
            "cost": cost,
            "claim_tp": len(pred & gold),
            "claim_fp": len(pred - gold),
            "claim_fn": len(gold - pred),
            "contradiction_tp": int(relation_found and contradiction_expected),
            "contradiction_fp": int(relation_found and not contradiction_expected),
            "contradiction_fn": int(not relation_found and contradiction_expected),
            "error_detect_tp": int(review_required and not correct),
            "error_detect_fp": int(review_required and correct),
            "error_detect_fn": int(not review_required and not correct),
            "explanation_completeness": explanation,
            "consistency": consistency,
            "execution_id": result["request_id"] if result else None,
            "consistency_tokens": repeat_tokens,
            "consistency_cost": repeat_cost,
            "consistency_latency": repeat_latency,
            "model_observations": [
                {
                    "model": response["model"],
                    "domain": example.domain,
                    "category": example.category,
                    "correct": correctness(
                        [
                            c["claim_text"]
                            for c in result["claims"]
                            if c["response_id"] == response["response_id"] and c["claim_type"] != "uncertain"
                        ],
                        example.expected_claims,
                        example.ground_truth is None,
                    ),
                }
                for response in (result["responses"] if result else [])
                if response["provider"] != "knowledge"
            ],
        }

    records = []
    for example in examples:
        for system in SYSTEMS:
            records.append(await run_system(example, system, len(correction_set), consistency_repeats))

    # Memory over time: F is re-run on the same test questions after 0..N held-out
    # corrections. Test answers never enter memory, so any gain must transfer from
    # earlier, differently worded reviewed questions.
    curve_records = {len(correction_set): [r for r in records if r["system"] == "F"]}
    for k in memory_checkpoints:
        if k not in curve_records:
            curve_records[k] = [await run_system(example, "F", k, 1) for example in examples]
    baseline = {r["example_id"]: r["correct"] for r in records if r["system"] == "E"}
    memory_curve = []
    for k in memory_checkpoints:
        rows = curve_records[k]
        seen = [r for r in rows if r["fact_in_corrections"]]
        unseen = [r for r in rows if not r["fact_in_corrections"]]
        memory_curve.append(
            {
                "corrections": k,
                "wrong_corrections": sum(1 for c in correction_set[:k] if c.reviewer_correct is False),
                "accuracy": _accuracy(rows),
                "accuracy_seen_facts": _accuracy(seen),
                "accuracy_unseen_facts": _accuracy(unseen),
                "gold_included_seen_facts": _gold_included(seen),
                "gold_included_unseen_facts": _gold_included(unseen),
                "seen_samples": len(seen),
                "unseen_samples": len(unseen),
                "E_accuracy_same_seen_facts": _accuracy(
                    [{"correct": baseline[r["example_id"]]} for r in seen]
                ),
                "E_accuracy_same_unseen_facts": _accuracy(
                    [{"correct": baseline[r["example_id"]]} for r in unseen]
                ),
            }
        )

    summary = {system: summarize([r for r in records if r["system"] == system]) for system in SYSTEMS}
    for system in SYSTEMS:
        rows = [r for r in records if r["system"] == system]
        summary[system]["by_evidence_condition"] = _breakdown(rows, "evidence_condition")
        summary[system]["by_response_pattern"] = _breakdown(rows, "response_pattern")
        summary[system]["gold_included_rate"] = _gold_included(rows)
    artifact = {
        "experiment_id": experiment_id,
        "dataset": str(path),
        "dataset_sha256": _sha256(path),
        "corpus": str(corpus_path) if corpus_path else None,
        "corpus_sha256": _sha256(corpus_path),
        "corrections": str(corrections_path) if corrections_path else None,
        "corrections_sha256": _sha256(corrections_path),
        "configuration": {
            "live": live,
            "models": [m.model_dump() for m in models],
            "prompt_version": "answer-v1",
            "consistency_repeats": consistency_repeats,
            "split": {
                "test_examples": len(examples),
                "corpus_documents": len(documents),
                "held_out_corrections": len(correction_set),
                "wrong_held_out_corrections": sum(1 for c in correction_set if c.reviewer_correct is False),
                "memory_checkpoints": memory_checkpoints,
            },
            "systems": {
                "A": "single model",
                "B": "original council",
                "C": "claim comparison/weighted aggregation",
                "D": "C + evidence retrieved from the shared corpus",
                "E": "D + confidence",
                "F": "E + memory built from the held-out correction set",
            },
        },
        "summary": summary,
        "memory_curve": memory_curve,
        "records": records,
        "limitations": [
            "Controlled synthetic dataset; not statistically significant.",
            "Mock provider and chairman decisions exercise the harness; they do not estimate real model performance.",
            "Evidence is retrieved from a shared synthetic corpus with supporting, partial, outdated, "
            "distractor and missing records; it is never copied from the answer key.",
            "System F memory comes only from a held-out synthetic correction set (including deliberate "
            "reviewer mistakes); it is not real human performance and never uses test answers.",
            "A/B score 0.5 is an uninformative baseline, not a model confidence prediction.",
            "Explanation completeness is a schema-coverage proxy, not a human quality judgment.",
        ],
    }
    with tracker.engine.begin() as conn:
        conn.execute(insert(db.experiments).values(id=experiment_id, payload=artifact))
        for system, values in summary.items():
            for name, value in values.items():
                if isinstance(value, (float, int)):
                    conn.execute(
                        insert(db.metrics).values(
                            id=uid(), experiment_id=experiment_id, name=f"{system}.{name}", value=value
                        )
                    )
        for point in memory_curve:
            if point["accuracy"] is not None:
                conn.execute(
                    insert(db.metrics).values(
                        id=uid(),
                        experiment_id=experiment_id,
                        name=f"F.memory_curve.{point['corrections']}.accuracy",
                        value=point["accuracy"],
                    )
                )
    target = Path(output)
    target.mkdir(parents=True, exist_ok=True)
    (target / "experiment.json").write_text(json.dumps(artifact, indent=2), encoding="utf8")
    with (target / "results.csv").open("w", newline="", encoding="utf8") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    for system, values in summary.items():
        (target / f"reliability-{system}.svg").write_text(reliability_svg(values), encoding="utf8")
    return artifact
