import csv
from collections import defaultdict


def summarize(path):

    groups = defaultdict(
        lambda: {
            "correct": 0,
            "total": 0,
            "errors": 0,
        }
    )

    with open(path, newline="", encoding="utf-8") as f:

        for row in csv.DictReader(f):

            key = (
                row["length_unit"],
                int(row["target_length"]),
                row["position"],
            )

            stat = groups[key]

            stat["total"] += 1

            if row["error"]:
                stat["errors"] += 1
            else:
                stat["correct"] += int(row["correct"])

    results = []

    for key, stat in sorted(groups.items()):

        unit, length, position = key

        total = stat["total"]
        errors = stat["errors"]
        correct = stat["correct"]
        valid = total - errors

        results.append({
            "length_unit": unit,
            "target_length": length,
            "position": position,
            "correct": correct,
            "total": total,
            "valid": valid,
            "errors": errors,
            "accuracy": correct / valid if valid else None,
            "error_rate": errors / total,
        })

    return results