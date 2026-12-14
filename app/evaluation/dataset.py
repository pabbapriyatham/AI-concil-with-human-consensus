"""Reproducible development fixtures and explicit system ablations.

The benchmark is split into three files with different roles (see
``scripts/create_development_dataset.py``):

* test examples (``DatasetExample``): questions plus a gold answer used only for scoring;
* an evidence corpus (``CorpusDocument``) that systems retrieve from;
* a held-out correction set (``CorrectionRecord``) that feeds human-validated memory.

Gold answers never flow into the evidence or the memory a system can see.
"""

import json
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from app.evidence import Evidence
from app.schemas import StrictModel


class DatasetExample(StrictModel):
    id: str
    question: str
    ground_truth: str | None
    expected_claims: list[str]
    # Per-example evidence is refused by the runner: hand-picked evidence written from the
    # answer key makes evidence-based systems trivially correct. Use a corpus instead.
    evidence: list[Evidence] = Field(default_factory=list)
    difficulty: Literal["easy", "medium", "hard"]
    category: Literal[
        "factual", "numerical", "temporal", "causal", "reasoning", "ambiguous", "conflicting-information"
    ]
    domain: str = "synthetic-registry"
    fixture_responses: list[str] = Field(min_length=3, max_length=3)
    provenance: str
    # Reporting metadata only; never passed to a system under test.
    fact_id: str | None = None
    evidence_condition: str | None = None
    response_pattern: str | None = None


class CorpusDocument(StrictModel):
    id: str
    text: str = Field(min_length=1)
    source: str
    source_quality: float = Field(ge=0, le=1)
    # Reporting metadata only (supporting/partial/outdated/distractor/...).
    kind: str | None = None
    fact_id: str | None = None

    def to_evidence(self):
        return Evidence(
            evidence_id=self.id,
            text=self.text,
            source=self.source,
            source_type="dataset",
            source_quality=self.source_quality,
            provenance={"synthetic": True, "corpus_document": self.id},
        )


class CorrectionRecord(StrictModel):
    id: str
    fact_id: str | None = None
    question: str
    model_claim: str = Field(min_length=1)
    action: Literal["ACCEPT", "CORRECT", "REJECT", "MARK_UNCERTAIN"]
    corrected_claim: str | None = None
    reviewer: str
    explanation: str
    # Whether the (synthetic) reviewer was right; used for reporting only.
    reviewer_correct: bool | None = None
    order: int = 0
    provenance: str

    @model_validator(mode="after")
    def check_correction(self):
        if self.action == "CORRECT" and not self.corrected_claim:
            raise ValueError("A CORRECT record requires corrected_claim")
        return self


def load_jsonl(path, model):
    path = Path(path)
    return [
        model.model_validate(json.loads(line))
        for line in path.read_text(encoding="utf8").splitlines()
        if line.strip()
    ]
