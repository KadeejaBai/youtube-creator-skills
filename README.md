# YouTube Creator Skills

A production line for one video at a time, run with Claude.

Each video gets its own folder. Every stage reads the file the previous stage
left there and adds its own, so you can stop on Tuesday, come back on Friday
and pick up in the right place.

```
idea-backlog.csv
      │  stage-ideas
      ▼
videos/my-video/
  brief.md      ← stage-brief      who it is for and what it promises
  outline.md    ← stage-outline    sections with a time budget
  takes.srt     ← your recording
  pacing.md     ← stage-pacing     where delivery drags or rushes
  titles.md     ← stage-titles     a shortlist of different angles
  upload.md     ← stage-upload     description, chapters, checklist
  review.md     ← stage-review     what the numbers suggest next
```

## Setup

As a Claude Code plugin:

```
/plugin marketplace add KadeejaBai/youtube-creator-skills
/plugin install youtube-creator@youtube-creator-skills
```

Or copy the folders inside `skills/` into `~/.claude/skills/`.

Then copy `channel-profile.md` into the folder where you keep your videos and
fill it in. The skills look for it there.

## Scripts

Six stages include a small script. They need Python 3.9 or newer, install
nothing, and work entirely on files on your computer.

| Stage | Script | Input | Reports |
| --- | --- | --- | --- |
| ideas | `rank_ideas.py` | CSV backlog | ideas ordered by value for effort |
| outline | `time_budget.py` | Markdown outline | spoken length of each section against its target |
| pacing | `pacing.py` | SRT or VTT | words per minute over time, and long pauses |
| titles | `compare_titles.py` | one title per line | length, and titles that are too alike |
| upload | `check_chapters.py` | description text | chapter list mistakes |
| review | `diagnose.py` | CSV of your videos | click and watch performance against your own medians |

Try one:

```bash
python3 skills/stage-ideas/scripts/rank_ideas.py examples/idea-backlog.csv
```

Run the tests:

```bash
python3 -m unittest discover tests
```

## Limits

- The scripts measure; they do not predict views.
- Speaking speed and score thresholds are starting points. Most can be changed
  with a flag, and your own past videos are a better guide than the defaults.
- `diagnose.py` compares you only with yourself. With fewer than five videos it
  declines to give a verdict.
- Nothing here signs in to YouTube or uploads anything.

## License

[MIT](LICENSE)
