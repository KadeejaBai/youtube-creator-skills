---
name: stage-upload
description: Prepare a finished video for upload with a description, a checked chapter list, disclosures and an accessibility checklist. Use when a video is edited and about to be uploaded.
---

# Stage 6: Upload

Goal: everything for the upload form in one file, with nothing left to remember.

## Gather

Ask for the final cut's section times, links mentioned on screen, music or
footage credits, and whether anything was sponsored, gifted or affiliate-linked.
Times from the outline are plans; use times from the finished edit.

## Write `upload.md`

1. **Summary**: two sentences based on the brief
2. **Links**: each with a few words on what it is
3. **Chapters**: one `m:ss Name` per line
4. **Credits and disclosures**

Then check the chapters:

```bash
python3 scripts/check_chapters.py upload.md --length 12:40
```

## Checklist

Go through these with the creator and record the answers:

- Captions corrected, especially names and technical terms
- Important on-screen text also spoken aloud
- Paid promotion setting matches the disclosure
- Audience setting chosen
- Every link opened once
- End screen does not cover anything important

Leave the upload itself to the creator.
