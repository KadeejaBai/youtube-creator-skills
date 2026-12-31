---
name: stage-outline
description: Build a timed video outline or full narration from a brief and check that it fits the target length. Use when someone needs a video outline, a script, or a script cut down to a set length.
---

# Stage 3: Outline

Goal: a section-by-section plan that fits the length promised in `brief.md`.

## Draft

Work backwards. Write the final result first, then list what the viewer must
see to believe it, then remove anything that supports neither.

Put the time budget in each heading:

```markdown
## Opening [0:20]
Narration goes here.
> Visual: finished desk, slow pan

## Measure the room [1:30]
```

Lines beginning with `>` are production notes and are not counted as speech.

Ask whether the creator wants bullet points or word-for-word narration. Use the
sample paragraph in `channel-profile.md` as the reference for tone.

## Measure

```bash
python3 scripts/time_budget.py outline.md --wpm 145
```

The timing is only meaningful for word-for-word narration. When a section is
over, cut an example or a step before trimming words. When it is well under,
check whether a demonstration fills the gap; that is fine if it is noted.

## Output

Save `outline.md`. After recording, export the captions and use `stage-pacing`.
