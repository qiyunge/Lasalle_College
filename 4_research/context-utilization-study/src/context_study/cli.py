import argparse
import asyncio
import csv
import json
from pathlib import Path
from context_study.adapters.mock import MockSampler
from context_study.experiments.runner import run
from context_study.analysis.summary import summarize

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/experiment.json")
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text(encoding="utf-8"))
    if config["backend"] == "mock":
        sampler = MockSampler()
    elif config["backend"] == "api":
        from context_study.adapters.api import APISampler
        sampler = APISampler(config)
    else:
        parser.error("backend must be mock or api")
    path = asyncio.run(run(config, sampler))
    summary = summarize(path)

    with (path.parent / "summary.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:

        if summary:
            writer = csv.DictWriter(
                f,
                fieldnames=list(summary[0]),
            )

            writer.writeheader()
            writer.writerows(summary)

    for item in summary:

        accuracy = item["accuracy"]

        accuracy_text = (
            f"{accuracy:.1%}"
            if accuracy is not None
            else "N/A"
        )

        print(
            f"{item['target_length']:>5} "
            f"{item['length_unit']} | "
            f"{item['position']:<9} | "
            f"accuracy={accuracy_text} | "
            f"errors={item['errors']}"
        )

    print(f"Saved: {path.parent}")

if __name__ == "__main__":
    main()
