#!/usr/bin/env python3
"""Compare the spoken length of each outline section with its time budget."""
import argparse
import re

HEADING = re.compile(r"^##\s+(?P<name>.*?)\s*(?:\[(?P<min>\d+):(?P<sec>[0-5]\d)\])?\s*$")


def sections(text):
    """Yield (name, budget_seconds or None, word_count) for each '##' section."""
    found = []
    for line in text.splitlines():
        heading = HEADING.match(line)
        if heading:
            budget = None
            if heading["min"] is not None:
                budget = int(heading["min"]) * 60 + int(heading["sec"])
            found.append([heading["name"], budget, 0])
        elif found and not line.lstrip().startswith((">", "#")):
            found[-1][2] += len(re.findall(r"\w[\w'’-]*", line))
    return [tuple(item) for item in found]


def clock(seconds):
    minutes, rest = divmod(round(seconds), 60)
    return f"{minutes}:{rest:02d}"


def verdict(spoken, budget, tolerance=0.15):
    if budget is None:
        return "no budget set"
    if spoken > budget * (1 + tolerance):
        return f"over by {clock(spoken - budget)}"
    if spoken < budget * (1 - tolerance):
        return f"{clock(budget - spoken)} unspoken"
    return "fits"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outline")
    parser.add_argument("--wpm", type=float, default=145, help="speaking speed (default 145)")
    args = parser.parse_args()
    if args.wpm <= 0:
        parser.error("--wpm must be above zero")
    with open(args.outline, encoding="utf-8") as handle:
        parts = sections(handle.read())
    if not parts:
        raise SystemExit("No '## Section [m:ss]' headings found.")
    total = 0
    for name, budget, words in parts:
        spoken = words / args.wpm * 60
        total += spoken
        print(f"{name}: {clock(spoken)} spoken, {verdict(spoken, budget)}")
    print(f"Total: {clock(total)} spoken")


if __name__ == "__main__":
    main()
