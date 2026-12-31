#!/usr/bin/env python3
"""Find mistakes in the chapter list of a video description."""
import argparse
import re

TIME = r"(?:(\d+):)?(\d{1,2}):(\d{2})"
CHAPTER = re.compile(r"^\s*(?:[-*]\s+)?" + TIME + r"\b\s*(.*)$")


def seconds(hours, minutes, secs):
    return int(hours or 0) * 3600 + int(minutes) * 60 + int(secs)


def parse(text):
    """Return [(start_seconds, name)] in the order written."""
    matches = (CHAPTER.match(line) for line in text.splitlines())
    return [(seconds(*m.groups()[:3]), m[4].strip(" -–—:")) for m in matches if m]


def problems(chapters, length=None):
    if not chapters:
        return ["no chapter lines found"]
    issues = []
    if len(chapters) < 3:
        issues.append("YouTube needs at least three chapters")
    if chapters[0][0] != 0:
        issues.append("the first chapter has to start at 0:00")
    starts = [start for start, _ in chapters]
    ends = starts[1:] + [length]
    for (start, name), end in zip(chapters, ends):
        label = name or f"chapter at {start} s"
        if not name:
            issues.append(f"{label} has no name")
        if end is None:
            continue
        if end <= start:
            issues.append(f"'{label}' starts at or after the point where it should end")
        elif end - start < 10:
            issues.append(f"'{label}' lasts {end - start} s; the minimum is 10 s")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("description")
    parser.add_argument("--length", help="video length as m:ss or h:mm:ss")
    args = parser.parse_args()
    length = None
    if args.length:
        match = re.fullmatch(TIME, args.length)
        if not match:
            parser.error("--length should look like 12:40 or 1:02:40")
        length = seconds(*match.groups())
    with open(args.description, encoding="utf-8") as handle:
        chapters = parse(handle.read())
    issues = problems(chapters, length)
    for issue in issues:
        print(f"Problem: {issue}")
    if issues:
        raise SystemExit(1)
    print(f"{len(chapters)} chapters, no problems found")


if __name__ == "__main__":
    main()
