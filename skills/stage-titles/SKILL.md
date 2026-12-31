---
name: stage-titles
description: Develop a shortlist of distinct video title angles from a brief, with a matching thumbnail concept for each. Use when naming or renaming a video, or preparing titles for a test.
---

# Stage 5: Titles

Goal: three titles that would attract the viewer for three different reasons.

## Generate by angle

Take the "Before → after" line from `brief.md` and write at least two titles for
each angle that honestly applies:

- **Outcome**: names the result
- **Obstacle**: names what is in the way
- **Constraint**: names a limit such as budget, space or time
- **Comparison**: sets two real options against each other
- **Story**: names what happened to you

Drop any title the video does not fully deliver on.

## Compare

Save one title per line and run:

```bash
python3 scripts/compare_titles.py titles.txt
```

The script points out long titles and pairs that use mostly the same words. Two
similar titles teach you little when tested, so keep the clearer one.

## Output

Write `titles.md` with three finalists. For each, give the angle and a
thumbnail concept in one sentence: a single subject, where it sits, and the
contrast that makes it readable when small. The creator makes the final choice.
