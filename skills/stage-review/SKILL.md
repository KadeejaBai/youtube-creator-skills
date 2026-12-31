---
name: stage-review
description: Review published videos against the channel's own medians for click-through and watched percentage, then choose one experiment. Use when someone asks how a video performed or what to change next time.
---

# Stage 7: Review

Goal: one experiment for the next video, based on the channel's own history.

## Prepare the data

Make a CSV from YouTube Studio with one row per video:

```csv
title,impressions,ctr,watched
Desk setup,12000,4.8,41
```

`ctr` and `watched` (average percentage viewed) are percentages. Compare videos
of similar length and age; leave out any that have been up for only a few days.

```bash
python3 scripts/diagnose.py videos.csv
```

## Read the groups

| Clicks | Watched | Look at first |
| --- | --- | --- |
| high | high | what this video shares with your other strong ones |
| high | low | whether the opening delivers what the title says |
| low | high | a different title angle |
| low | low | the idea, back in `stage-ideas` |

These are prompts for a conversation. Click-through often falls as a video is
shown to a wider audience, so check impressions before calling it a failure.

## Output

Write `review.md`: what happened, one possible explanation, one thing to change
next time, and the result that would show the explanation was wrong. Update
the `demand` and `fit` ratings in the backlog if this changed your mind.
