#!/usr/bin/env python3
"""List title lengths and find titles that share most of their words."""
import argparse
import re
from itertools import combinations

YOUTUBE_LIMIT = 100
COMMON = set("a an and are for from how i in is it my of on or the this to what why with you your".split())


def keywords(title):
    return set(re.findall(r"\w+", title.lower())) - COMMON


def overlap(first, second):
    """Shared keywords as a fraction of the shorter title's keywords."""
    a, b = keywords(first), keywords(second)
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("titles", help="text file with one title per line")
    parser.add_argument("--long", type=int, default=65, help="mark titles longer than this")
    parser.add_argument("--alike", type=float, default=0.6, help="overlap that counts as alike")
    args = parser.parse_args()
    with open(args.titles, encoding="utf-8-sig") as handle:
        titles = [line.strip() for line in handle if line.strip()]
    for number, title in enumerate(titles, start=1):
        note = ""
        if len(title) > YOUTUBE_LIMIT:
            note = f"  exceeds YouTube's {YOUTUBE_LIMIT}-character limit"
        elif len(title) > args.long:
            note = "  may be shortened on some screens"
        print(f"[{number}] {title} ({len(title)}){note}")
    for (i, first), (j, second) in combinations(enumerate(titles, start=1), 2):
        shared = overlap(first, second)
        if shared >= args.alike:
            print(f"[{i}] and [{j}] are alike: {shared:.0%} of keywords shared")


if __name__ == "__main__":
    main()
