#!/usr/bin/env python3
"""Group videos by click-through and watched percentage against channel medians."""
import argparse
import csv
from statistics import median

NEXT_STEP = {
    (True, True): "strong on both",
    (True, False): "clicked, then left: check the opening",
    (False, True): "kept viewers, few clicks: try another title angle",
    (False, False): "below usual on both: revisit the idea",
}


def percent(text):
    return float(text.strip().rstrip("%"))


def load(rows, min_impressions=0):
    videos = []
    for line, row in enumerate(rows, start=2):
        try:
            impressions = int(row["impressions"].replace(",", ""))
            video = (row["title"], percent(row["ctr"]), percent(row["watched"]))
        except (AttributeError, KeyError, ValueError) as err:
            raise SystemExit(f"Line {line}: {err}")
        if impressions >= min_impressions:
            videos.append(video)
    return videos


def diagnose(videos):
    """Return (median_ctr, median_watched, [(title, next_step)])."""
    usual_ctr = median(v[1] for v in videos)
    usual_watched = median(v[2] for v in videos)
    results = [(t, NEXT_STEP[c >= usual_ctr, w >= usual_watched]) for t, c, w in videos]
    return usual_ctr, usual_watched, results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("videos")
    parser.add_argument("--min-impressions", type=int, default=500)
    args = parser.parse_args()
    with open(args.videos, newline="", encoding="utf-8-sig") as handle:
        videos = load(csv.DictReader(handle), args.min_impressions)
    if len(videos) < 5:
        raise SystemExit(f"Only {len(videos)} usable videos; at least 5 are needed.")
    ctr, watched, results = diagnose(videos)
    print(f"Channel medians: {ctr:.1f}% click-through, {watched:.1f}% watched")
    for title, step in results:
        print(f"{title}: {step}")


if __name__ == "__main__":
    main()
