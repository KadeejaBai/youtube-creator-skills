#!/usr/bin/env python3
"""Report uneven speaking pace and long pauses from an SRT or VTT file."""
import argparse
import re
from statistics import median

STAMP = r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{3})"
TIMING = re.compile(STAMP + r"\s*-->\s*" + STAMP)


def to_seconds(hours, minutes, seconds, millis):
    return int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds) + int(millis) / 1000


def read_captions(text):
    """Return [(start, end, word_count)] in time order."""
    captions = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        lines = block.splitlines()
        for index, line in enumerate(lines):
            timing = TIMING.search(line)
            if timing:
                parts = timing.groups()
                speech = re.sub(r"<[^>]+>", "", " ".join(lines[index + 1:]))
                captions.append((to_seconds(*parts[:4]), to_seconds(*parts[4:]), len(speech.split())))
                break
    return sorted(captions)


def pace(captions, window):
    """Words per minute per window; words are spread evenly over each caption."""
    if not captions:
        return []
    finish = max(end for _, end, _ in captions)
    result = []
    start = 0
    while start < finish:
        stop = min(start + window, finish)
        words = 0.0
        for begin, end, count in captions:
            shared = min(end, stop) - max(begin, start)
            if shared > 0:
                words += count * shared / (end - begin)
        # A short remainder gives a misleading rate, so leave it out.
        if stop - start >= window / 2 or not result:
            result.append((start, words * 60 / (stop - start)))
        start += window
    return result


def pauses(captions, minimum):
    found = []
    spoken_until = None
    for begin, end, count in captions:
        if not count:
            continue
        if spoken_until is not None and begin - spoken_until >= minimum:
            found.append((spoken_until, begin - spoken_until))
        spoken_until = end if spoken_until is None else max(spoken_until, end)
    return found


def clock(seconds):
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captions")
    parser.add_argument("--window", type=float, default=30, help="seconds per window")
    parser.add_argument("--pause", type=float, default=2, help="shortest pause to list")
    parser.add_argument("--spread", type=float, default=0.25, help="allowed distance from the median")
    args = parser.parse_args()
    if args.window <= 0:
        parser.error("--window must be above zero")
    with open(args.captions, encoding="utf-8-sig") as handle:
        captions = read_captions(handle.read())
    if not captions:
        raise SystemExit("No captions found.")
    windows = pace(captions, args.window)
    usual = median(rate for _, rate in windows)
    print(f"Median pace: {usual:.0f} words per minute")
    for start, rate in windows:
        note = ""
        if rate < usual * (1 - args.spread):
            note = "  slow"
        elif rate > usual * (1 + args.spread):
            note = "  fast"
        print(f"{clock(start):>6}  {rate:4.0f}{note}")
    for at, length in pauses(captions, args.pause):
        print(f"{clock(at):>6}  pause of {length:.1f} s")


if __name__ == "__main__":
    main()
