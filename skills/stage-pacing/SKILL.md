---
name: stage-pacing
description: Analyse speaking pace and long pauses in a recorded video from its SRT or VTT captions. Use when a recording feels slow, rushed or uneven, or before starting an edit.
---

# Stage 4: Pacing

Goal: a short list of places worth looking at before editing begins.

## Measure

Export captions as SRT or VTT, save them as `takes.srt`, and run:

```bash
python3 scripts/pacing.py takes.srt --window 30 --pause 2
```

Each window is compared with the median of the same recording, so a naturally
fast speaker is not marked as rushed throughout.

## Interpret

Read the words around each result before commenting on it.

| Result | Could be a problem | Could be intentional |
| --- | --- | --- |
| slow | searching for words | a demonstration on screen |
| fast | reading, or nerves | a recap |
| pause | a lost thought | time to look at something |

Automatic captions often have loose timing, so treat a pause as a place to
check and not as an exact cut point.

## Output

Write `pacing.md` with up to five entries: time, what happens there, and either
"trim", "re-record" or "leave". Ask about any entry where the picture matters,
because the captions do not show it.
