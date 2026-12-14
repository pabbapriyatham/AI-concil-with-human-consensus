"""Generate the controlled synthetic development benchmark (no invented real-world truth).

Three separate files are written so that no system ever sees a gold answer:

* datasets/development.jsonl  - the TEST split (42 questions, 6 per category). Gold answers
  live only in ``ground_truth``/``expected_claims`` and are used for scoring only.
* datasets/corpus.jsonl       - an evidence corpus shared by every question. Systems D-F must
  retrieve from it; nothing is hand-picked per question. It contains paraphrased supporting
  records, partial records, stale (outdated, wrong) records, confusable distractor records
  about other items, and nothing at all for some items.
* datasets/corrections.jsonl  - a held-out human-correction set: earlier, differently worded
  questions whose reviewer decisions are recorded separately from the test answers. Some
  corrections concern facts the test set later asks about ("seen"), others do not, and the
  synthetic reviewer is deliberately imperfect (2 of 30 corrections are wrong).

Everything is deterministic so results are reproducible.
"""

import json
from pathlib import Path

CATEGORIES = [
    "factual",
    "numerical",
    "temporal",
    "causal",
    "reasoning",
    "ambiguous",
    "conflicting-information",
]
ANSWERABLE = {"factual", "numerical", "temporal", "causal", "reasoning"}
TEST_LETTERS = "ABCDEF"
CORRECTION_ONLY_LETTERS = "GHI"
DISTRACTOR_LETTERS = "PQR"
# Test facts that also appear (under a different question) in the correction set.
SEEN_TEST_LETTERS = "ABC"
# Response patterns of the three fixture models: index 0 is the single-model baseline (A).
PATTERNS = {
    "majority_wrong": ("bad", "bad", "good"),
    "majority_right": ("good", "good", "bad"),
    "all_wrong": ("bad", "bad", "bad"),
    "all_right": ("good", "good", "good"),
}
PATTERN_CYCLE = [
    "majority_wrong",
    "majority_right",
    "all_wrong",
    "majority_wrong",
    "all_right",
    "majority_right",
]
CONDITION_CYCLE = ["supporting", "partial", "outdated", "missing", "supporting+outdated", "distractor"]
# Reviewer mistakes in the correction set: (category, letter) whose correction is wrong.
NOISY_CORRECTIONS = {("numerical", "B"), ("causal", "H")}
SYNTHETIC = "Authored controlled synthetic development fixture. Not real-model performance data."


def subject(category, letter):
    return f"Registry item {category.replace('-', ' ')} {letter}"


def statements(category, letter):
    """Return (true statement, plausible wrong statement) for an item."""
    s = subject(category, letter)
    i = ord(letter) - 65
    if category == "factual":
        return f"{s} is enabled.", f"{s} is not enabled."
    if category == "numerical":
        return f"{s} has {12 + i} units.", f"{s} has {15 + i} units."
    if category in {"temporal", "conflicting-information"}:
        return f"{s} was completed in {2021 + i}.", f"{s} was completed in {2020 + i}."
    if category == "causal":
        return f"{s} was caused by cooling.", f"{s} was not caused by cooling."
    if category == "reasoning":
        return f"{s} totals {18 + i} units.", f"{s} totals {22 + i} units."
    hedge = f"{s} may have been completed in 2021."
    return hedge, hedge


def doc(identity, text, source, quality, kind, fact_id):
    # ``kind`` and ``fact_id`` are analysis metadata; the runner never passes them to a system.
    return {
        "id": identity,
        "text": text,
        "source": source,
        "source_quality": quality,
        "kind": kind,
        "fact_id": fact_id,
    }


def corpus_documents(category, letter, condition):
    """Evidence records for one item, written independently of the answer key's wording."""
    fact_id = f"{category}:{letter}"
    good, bad = statements(category, letter)
    good_core, bad_core = good.rstrip("."), bad.rstrip(".")
    key = f"{category}-{letter}".lower()
    docs = []
    if category == "ambiguous":
        if condition in {"supporting", "partial", "supporting+outdated"}:
            docs.append(
                doc(
                    f"doc-{key}-note",
                    f"Operations note: the registry does not establish when {subject(category, letter)} was "
                    "completed. Follow-up has been requested.",
                    "operations notes",
                    0.6,
                    "non-committal",
                    fact_id,
                )
            )
        return docs
    if category == "conflicting-information":
        docs.append(doc(f"doc-{key}-1", f"Site log: {good_core}.", "site log", 0.7, "conflicting", fact_id))
        docs.append(
            doc(f"doc-{key}-2", f"Vendor report: {bad_core}.", "vendor report", 0.7, "conflicting", fact_id)
        )
        return docs
    if "supporting" in condition:
        docs.append(
            doc(
                f"doc-{key}-current",
                f"Audit record 2024: following the configuration review, {good_core}. "
                "The record was countersigned by the operations desk.",
                "registry audit 2024",
                0.9,
                "supporting",
                fact_id,
            )
        )
    if condition == "partial":
        docs.append(
            doc(
                f"doc-{key}-partial",
                f"{subject(category, letter)} was reviewed by the operations desk in 2024. "
                "The relevant field was left blank in the review form.",
                "registry review form",
                0.8,
                "partial",
                fact_id,
            )
        )
    if "outdated" in condition:
        docs.append(
            doc(
                f"doc-{key}-stale",
                f"Archived 2019 snapshot: {bad_core}.",
                "archived registry snapshot 2019",
                0.5,
                "outdated",
                fact_id,
            )
        )
    # "distractor" and "missing" add nothing about this item; distractor records about
    # confusable items are added to the corpus separately.
    return docs


def main(root=Path("datasets")):
    tests, corpus, corrections = [], [], []
    for c_index, category in enumerate(CATEGORIES):
        answerable = category in ANSWERABLE
        for i, letter in enumerate(TEST_LETTERS):
            good, bad = statements(category, letter)
            pattern = PATTERN_CYCLE[(i + c_index) % len(PATTERN_CYCLE)]
            condition = CONDITION_CYCLE[(i + c_index) % len(CONDITION_CYCLE)]
            corpus.extend(corpus_documents(category, letter, condition))
            responses = [good if side == "good" else bad for side in PATTERNS[pattern]]
            tests.append(
                {
                    "id": f"{category}-{i:02d}",
                    "fact_id": f"{category}:{letter}",
                    "question": f"According to the supplied registry, what can be established about "
                    f"{subject(category, letter)}?",
                    "ground_truth": good if answerable else None,
                    "expected_claims": [good] if answerable else [],
                    "evidence": [],
                    "evidence_condition": condition,
                    "response_pattern": "hedged" if category == "ambiguous" else pattern,
                    "difficulty": "easy" if answerable else "hard",
                    "category": category,
                    "fixture_responses": responses,
                    "provenance": SYNTHETIC,
                }
            )
        if not answerable:
            continue
        # Confusable records about items that are never asked about.
        for letter in DISTRACTOR_LETTERS:
            _, bad = statements(category, letter)
            corpus.append(
                doc(
                    f"doc-{category}-{letter}-distractor".lower(),
                    f"Registry extract: {bad.rstrip('.')}.",
                    "registry extract",
                    0.8,
                    "distractor",
                    f"{category}:{letter}",
                )
            )
        for letter in CORRECTION_ONLY_LETTERS:
            corpus.extend(corpus_documents(category, letter, "supporting"))
        for letter in SEEN_TEST_LETTERS + CORRECTION_ONLY_LETTERS:
            good, bad = statements(category, letter)
            noisy = (category, letter) in NOISY_CORRECTIONS
            # The panel's earlier answer that was put up for review: right for B and G only.
            model_claim = good if letter in "BG" else bad
            reviewer_claim = bad if noisy else good
            action = "ACCEPT" if model_claim == reviewer_claim else "CORRECT"
            corrections.append(
                {
                    "id": f"correction-{category}-{letter}".lower(),
                    "fact_id": f"{category}:{letter}",
                    "question": "Review request: which value does the registry hold for "
                    f"{subject(category, letter)}?",
                    "model_claim": model_claim,
                    "action": action,
                    "corrected_claim": reviewer_claim if action == "CORRECT" else None,
                    "reviewer": "synthetic reviewer R1",
                    "explanation": "Synthetic held-out correction; not real human performance.",
                    "reviewer_correct": not noisy,
                    "provenance": SYNTHETIC,
                }
            )
    # Interleave corrections over time so that every checkpoint mixes categories and letters.
    corrections = [row for offset in range(6) for row in corrections[offset::6]]
    for order, row in enumerate(corrections):
        row["order"] = order
    root.mkdir(parents=True, exist_ok=True)
    for name, rows in [("development", tests), ("corpus", corpus), ("corrections", corrections)]:
        target = root / f"{name}.jsonl"
        target.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf8")
        print(f"Wrote {len(rows)} rows to {target}")


if __name__ == "__main__":
    main()
