---
name: stage-animate
description: Make a narrated, animated vertical video (YouTube Short) from a six-line script, as an MP4. Use when someone wants an animated or faceless video, or a Short made without filming.
---

# Optional stage: Animate

Goal: a finished 1080 × 1920 MP4 of about 20 seconds, made without a camera. It
replaces recording and `stage-pacing` for simple ideas.

## Choose a template

| Template | Suits | Six beats |
| --- | --- | --- |
| `cards` | three prompts, then act on one | hook, card 1, card 2, card 3, card 3 moves to the top, close |
| `split` | dividing an amount across four weeks | hook, income, deductions, division, weekly figure, close |
| `lists` | swapping one list for another | old list, new list appears, three items, morning, both lists, close |

If the idea fits none of them, say so. Do not force it; a new scene can be added
to `scripts/scenes.html`.

## Write the storyboard

Copy the closest file from `examples/` and change it. Keep exactly six lines,
each under about 14 words, and make each match its beat. Write "you", not "I":
an AI narrator has no experiences to describe. Label invented figures as an
example, and leave out claims the creator cannot support.

## Set up once

Needs Python 3.9 or newer, ffmpeg and Chrome.

```bash
pip install -r requirements.txt
playwright install chromium   # or set CHROME_PATH to an installed Chrome
```

For narration, download `kokoro-v1.0.int8.onnx` and `voices-v1.0.bin` from the
[kokoro-onnx model release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0)
into a `models` folder. The captions look best with the Poppins font installed.

## Make it

```bash
python3 scripts/make_short.py storyboard.json frames --stills
python3 scripts/make_short.py storyboard.json short.mp4 --models models
```

Look at every test frame for clipped or overlapping text before the full
render. `--no-voice` leaves room for the creator's own narration.

## Hand over

Ask the creator to listen all the way through, since pronunciation can slip.
Remind them to answer YouTube's questions about AI use truthfully, and to avoid
publishing many near-identical videos: YouTube does not allow mass-produced or
repetitive content to earn money. Continue with `stage-upload`; a Short needs no
chapters.
