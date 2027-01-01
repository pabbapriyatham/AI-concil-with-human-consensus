import argparse
import asyncio
import os

from app.evaluation.runner import evaluate
from app.knowledge.store import Store

parser = argparse.ArgumentParser()
parser.add_argument("--dataset", default="datasets/development.jsonl")
parser.add_argument("--output", default="artifacts/evaluation")
parser.add_argument("--corpus", help="Evidence corpus (default: corpus.jsonl next to the dataset)")
parser.add_argument(
    "--corrections", help="Held-out human-correction set (default: corrections.jsonl next to the dataset)"
)
parser.add_argument("--limit", type=int)
parser.add_argument(
    "--live", action="store_true", help="Uses paid configured providers; default is free fixtures"
)
parser.add_argument("--repeats", type=int, help="Consistency repetitions; default 2 offline, 1 live")
args = parser.parse_args()
os.environ["DEV_MODE"] = "false" if args.live else "true"
result = asyncio.run(
    evaluate(
        args.dataset,
        args.output,
        store=Store(initialize=True),
        live=args.live,
        limit=args.limit,
        consistency_repeats=args.repeats or (1 if args.live else 2),
        corpus=args.corpus,
        corrections=args.corrections,
    )
)
print("Experiment", result["experiment_id"])
for system, metrics in result["summary"].items():
    print(
        system,
        "accuracy",
        round(metrics["accuracy"], 3),
        "Brier",
        round(metrics["brier"], 3) if metrics["brier"] is not None else "unavailable",
        "ECE",
        round(metrics["ece"], 3) if metrics["ece"] is not None else "unavailable",
        "coverage",
        round(metrics["coverage"], 3),
        "gold-included",
        round(metrics["gold_included_rate"], 3) if metrics["gold_included_rate"] is not None else "n/a",
        "samples",
        metrics["samples"],
    )
print("Memory over time (system F, test questions disjoint from the corrections):")
for point in result["memory_curve"]:
    fmt = lambda v: "n/a" if v is None else round(v, 3)  # noqa: E731
    print(
        f"  after {point['corrections']} corrections ({point['wrong_corrections']} wrong):",
        "accuracy",
        fmt(point["accuracy"]),
        f"seen facts {fmt(point['accuracy_seen_facts'])} (n={point['seen_samples']}, E={fmt(point['E_accuracy_same_seen_facts'])},"
        f" gold-included {fmt(point['gold_included_seen_facts'])})",
        f"unseen facts {fmt(point['accuracy_unseen_facts'])} (n={point['unseen_samples']}, E={fmt(point['E_accuracy_same_unseen_facts'])})",
    )
print("DEVELOPMENT FIXTURES ONLY: not real-model accuracy or statistical significance.")
