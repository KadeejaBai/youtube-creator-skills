#!/usr/bin/env python3
"""Order a CSV of video ideas by value for effort."""
import argparse
import csv
import math

RATINGS = ("demand", "fit", "shelf_life")


def score(row):
    """Geometric mean of the ratings, discounted gently as hours grow."""
    ratings = [float(row[name]) for name in RATINGS]
    hours = float(row["hours"])
    if any(not 1 <= r <= 5 for r in ratings):
        raise ValueError("ratings must be between 1 and 5")
    if not hours > 0:
        raise ValueError("hours must be above zero")
    return math.prod(ratings) ** (1 / len(ratings)) / math.log2(hours + 2)


def rank(rows, max_hours=None):
    """Return (kept, over_budget); kept is a list of (score, row), best first."""
    kept, over = [], []
    for line, row in enumerate(rows, start=2):
        try:
            value = score(row)
        except (KeyError, TypeError, ValueError) as err:
            raise SystemExit(f"Line {line}: {err}")
        if max_hours is not None and float(row["hours"]) > max_hours:
            over.append(row)
        else:
            kept.append((value, row))
    kept.sort(key=lambda pair: pair[0], reverse=True)
    return kept, over


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backlog")
    parser.add_argument("--max-hours", type=float, help="set aside ideas that take longer")
    args = parser.parse_args()
    with open(args.backlog, newline="", encoding="utf-8-sig") as handle:
        kept, over = rank(csv.DictReader(handle), args.max_hours)
    for place, (value, row) in enumerate(kept, start=1):
        print(f"{place}. {row['idea']} (score {value:.2f}, {row['hours']} h)")
    for row in over:
        print(f"-  {row['idea']} (over budget at {row['hours']} h; could it be split?)")


if __name__ == "__main__":
    main()
