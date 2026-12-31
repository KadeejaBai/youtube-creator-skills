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
  takes.srt     ← your recording, or stage-animate to make a Short instead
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

Most stages include a small script. Apart from `make_short.py`, they need only
Python 3.9 or newer, with nothing to install. All of them work on files on your
computer.

| Stage | Script | Input | Reports |
| --- | --- | --- | --- |
| ideas | `rank_ideas.py` | CSV backlog | ideas ordered by value for effort |
| outline | `time_budget.py` | Markdown outline | spoken length of each section against its target |
| animate | `make_short.py` | JSON storyboard | a narrated, animated vertical MP4 |
| pacing | `pacing.py` | SRT or VTT | words per minute over time, and long pauses |
| titles | `compare_titles.py` | one title per line | length, and titles that are too alike |
| upload | `check_chapters.py` | description text | chapter list mistakes |
| review | `diagnose.py` | CSV of your videos | click and watch performance against your own medians |

Try one:

```bash
python3 skills/stage-ideas/scripts/rank_ideas.py examples/idea-backlog.csv
```

## Animated Shorts

`stage-animate` draws, narrates and scores a video of about 20 seconds from six
lines of text. It has three templates, with a working storyboard for each in
`skills/stage-animate/examples/`. It needs ffmpeg, Chrome, a few Python packages
and a voice model; see its [setup notes](skills/stage-animate/SKILL.md#set-up-once).

## Daily posting

GitHub Actions can make and upload one Short a day from the storyboards in
`queue/`. It is off until you connect your channel: see
[automation/README.md](automation/README.md).

## Tests


```bash
python3 -m unittest discover tests
```

## Limits

- The scripts measure; they do not predict views.
- Speaking speed and score thresholds are starting points. Most can be changed
  with a flag, and your own past videos are a better guide than the defaults.
- `diagnose.py` compares you only with yourself. With fewer than five videos it
  declines to give a verdict.
- The skills never upload. Only the optional daily posting does, and only after
  you connect it.

## License

[MIT](LICENSE). The narration model and Python packages are installed separately
and have their own licences.
