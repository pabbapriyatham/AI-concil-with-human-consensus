import asyncio
import json
from pathlib import Path

import pytest

from app.claims.normalizer import normalize_claim
from app.evaluation.dataset import CorpusDocument, CorrectionRecord, DatasetExample, load_jsonl
from app.evaluation.metrics import classification_metrics, correctness
from app.evaluation.runner import build_memory, check_independence, evaluate
from app.knowledge.store import Store
from scripts.create_development_dataset import main as generate_dataset


def test_dataset_schema_and_categories():
    rows = [
        DatasetExample.model_validate(json.loads(line))
        for line in Path("datasets/development.jsonl").read_text().splitlines()
    ]
    assert len(rows) == 42 and len({r.category for r in rows}) == 7


def test_reproducible_exports(tmp_path):
    store = Store("sqlite:///:memory:", initialize=True)
    result = asyncio.run(evaluate("datasets/development.jsonl", tmp_path, store=store, limit=1))
    assert set(result["summary"]) == set("ABCDEF")
    assert len(result["records"]) == 6
    assert (tmp_path / "results.csv").exists()
    assert (tmp_path / "reliability-E.svg").exists()
    assert result["configuration"]["live"] is False
    assert result["corpus_sha256"] and result["corrections_sha256"]
    assert [p["corrections"] for p in result["memory_curve"]] == [0, 10, 20, 30]
    assert result["memory_curve"][0]["seen_samples"] == 0
    profile = store.reliability_profiles().profile("mock:fixture-0", "synthetic-registry", "factual")
    assert profile["samples"] == 1 and profile["accuracy"] == 0


def test_metrics_and_abstention():
    assert correctness([], [], True)
    assert not correctness(["invented"], [], True)
    assert classification_metrics(2, 1, 1)["f1"] == 2 / 3


def _split():
    return (
        load_jsonl("datasets/development.jsonl", DatasetExample),
        load_jsonl("datasets/corpus.jsonl", CorpusDocument),
        load_jsonl("datasets/corrections.jsonl", CorrectionRecord),
    )


def test_committed_dataset_matches_generator(tmp_path):
    generate_dataset(tmp_path)
    for name in ["development", "corpus", "corrections"]:
        assert (tmp_path / f"{name}.jsonl").read_text() == Path(f"datasets/{name}.jsonl").read_text()


def test_systems_cannot_see_gold_answers():
    tests, corpus, corrections = _split()
    check_independence(tests, corpus, corrections)
    gold = {normalize_claim(c) for t in tests for c in t.expected_claims}
    assert all(not t.evidence for t in tests)
    assert all(normalize_claim(d.text) not in gold for d in corpus)
    # Evidence conditions are mixed, not always supporting.
    assert {t.evidence_condition for t in tests} >= {
        "supporting",
        "partial",
        "outdated",
        "missing",
        "distractor",
    }
    assert {d.kind for d in corpus} >= {"supporting", "partial", "outdated", "distractor"}
    # Corrections are a separate, differently worded set; some facts overlap, most rows do not.
    assert not {c.id for c in corrections} & {t.id for t in tests}
    assert not {c.question for c in corrections} & {t.question for t in tests}
    seen = {c.fact_id for c in corrections} & {t.fact_id for t in tests}
    assert 0 < len(seen) < len(tests)
    assert any(c.reviewer_correct is False for c in corrections)


def test_independence_guard_rejects_leaks():
    tests, corpus, corrections = _split()
    leaked = tests[0].model_copy(update={"evidence": [corpus[0].to_evidence()]})
    with pytest.raises(ValueError, match="per-example evidence"):
        check_independence([leaked], corpus, corrections)
    gold_doc = CorpusDocument(id="leak", text=tests[0].expected_claims[0], source="x", source_quality=1)
    with pytest.raises(ValueError, match="verbatim copy"):
        check_independence(tests, corpus + [gold_doc], corrections)
    reused = corrections[0].model_copy(update={"question": tests[0].question})
    with pytest.raises(ValueError, match="question text"):
        check_independence(tests, corpus, [reused])


def test_memory_comes_only_from_correction_set():
    _, _, corrections = _split()
    store = Store("sqlite:///:memory:", initialize=True)
    build_memory(store, corrections[:5])
    validated = {k["claim"] for k in store.list_knowledge("VALIDATED")}
    expected = {c.corrected_claim if c.action == "CORRECT" else c.model_claim for c in corrections[:5]}
    assert validated == expected


def test_old_gold_evidence_dataset_is_refused(tmp_path):
    row = json.loads(Path("datasets/development.jsonl").read_text().splitlines()[0])
    row["evidence"] = [{"text": row["ground_truth"], "source": "gold", "source_type": "dataset"}]
    dataset = tmp_path / "legacy.jsonl"
    dataset.write_text(json.dumps(row) + "\n")
    with pytest.raises(ValueError, match="per-example evidence"):
        asyncio.run(evaluate(dataset, tmp_path / "out", corpus="", corrections=""))
