---
name: stage-ideas
description: Rank a backlog of video ideas by value for effort and choose the next one to make. Use when someone has several video ideas and cannot decide, or wants to start or tidy an idea list.
---

# Stage 1: Ideas

Goal: leave with one chosen idea and a reason for choosing it.

## Steps

1. Look for `idea-backlog.csv` in the working folder. If there is none, collect
   the ideas from the conversation and create it with these columns:
   - `idea`: a plain description
   - `demand`: 1 to 5, evidence that people want it
   - `fit`: 1 to 5, how well it suits this channel
   - `hours`: total work, including editing
   - `shelf_life`: 1 to 5, where 5 stays useful for years
2. Agree the ratings with the creator. For `demand`, ask what the evidence is. A
   rating with no evidence should not go above 3.
3. Run the script:

   ```bash
   python3 scripts/rank_ideas.py idea-backlog.csv --max-hours 10
   ```

4. Discuss the top two. The ranking is arithmetic on rough guesses, so a strong
   preference from the creator settles it.

## Output

Create `videos/<short-name>/` for the winner and continue with `stage-brief`.
