import json
import sys
import unittest
from pathlib import Path

for folder in (Path(__file__).parent.parent / "skills").glob("*/scripts"):
    sys.path.insert(0, str(folder))

sys.path.insert(0, str(Path(__file__).parent.parent / "automation"))

import check_chapters
import compare_titles
import diagnose
import make_short
import pacing
import rank_ideas
import time_budget
import upload


def idea(name, hours, rating=4):
    return {"idea": name, "demand": rating, "fit": rating, "shelf_life": rating, "hours": hours}


class Ideas(unittest.TestCase):
    def test_less_work_ranks_higher_when_ratings_match(self):
        kept, over = rank_ideas.rank([idea("big", 20), idea("small", 3), idea("huge", 90)], 50)
        self.assertEqual([row["idea"] for _, row in kept], ["small", "big"])
        self.assertEqual(over[0]["idea"], "huge")

    def test_bad_rating_is_reported(self):
        with self.assertRaises(SystemExit):
            rank_ideas.rank([idea("typo", 3, rating=9)])


class Outline(unittest.TestCase):
    def test_notes_are_not_speech(self):
        text = "# Title\n## Intro [0:20]\none two three\n> Visual: a desk\n## End\nbye"
        self.assertEqual(time_budget.sections(text), [("Intro", 20, 3), ("End", None, 1)])

    def test_verdict(self):
        self.assertEqual(time_budget.verdict(90, 60), "over by 0:30")
        self.assertEqual(time_budget.verdict(60, 60), "fits")


class Animate(unittest.TestCase):
    def test_examples_are_valid(self):
        folder = Path(__file__).parent.parent / "skills/stage-animate/examples"
        boards = [json.loads(f.read_text(encoding="utf-8")) for f in folder.glob("*.json")]
        self.assertEqual({b["template"] for b in boards}, set(make_short.CHORDS))
        self.assertEqual([make_short.check(b) for b in boards], [[]] * 3)

    def test_mistakes_are_reported(self):
        board = {"template": "split", "brand": "Me", "lines": ["one"],
                 "data": {"currency": "£", "income": 10, "bills": 9, "savings": 5}}
        self.assertEqual(len(make_short.check(board)), 2)

    def test_estimated_timing_does_not_overlap(self):
        marks, end = make_short.silent_marks(["a b c"] * 6)
        self.assertTrue(all(a[1] < b[0] for a, b in zip(marks, marks[1:])))
        self.assertGreater(end, marks[-1][1])


class Pacing(unittest.TestCase):
    SRT = "1\n00:00:00,000 --> 00:00:10,000\n" + "word " * 20 + "\n\n2\n00:00:15,000 --> 00:00:20,000\nfive more words right here\n"

    def test_pause_and_rate(self):
        captions = pacing.read_captions(self.SRT)
        self.assertEqual(pacing.pauses(captions, 2), [(10.0, 5.0)])
        rates = [round(rate) for _, rate in pacing.pace(captions, 10)]
        self.assertEqual(rates, [120, 30])

    def test_vtt_without_hours(self):
        self.assertEqual(pacing.read_captions("WEBVTT\n\n00:01.000 --> 00:02.500\n<c>hi</c> there"), [(1.0, 2.5, 2)])


class Titles(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(compare_titles.overlap("My tiny studio", "The tiny studio tour"), 1.0)
        self.assertEqual(compare_titles.overlap("Tiny studio", "Backup plan"), 0.0)


class Chapters(unittest.TestCase):
    def test_valid_list(self):
        chapters = check_chapters.parse("Hello\n0:00 Start\n- 1:05 Middle\n1:00:00 End")
        self.assertEqual(chapters, [(0, "Start"), (65, "Middle"), (3600, "End")])
        self.assertEqual(check_chapters.problems(chapters, 3700), [])

    def test_mistakes(self):
        found = check_chapters.problems([(5, "Late"), (9, "Short")], 60)
        self.assertEqual(len(found), 3)


class Review(unittest.TestCase):
    def test_groups(self):
        rows = [{"title": t, "impressions": "1,000", "ctr": c, "watched": w}
                for t, c, w in [("a", "8%", "20"), ("b", "2", "60"), ("c", "5", "40")]]
        _, _, results = diagnose.diagnose(diagnose.load(rows))
        self.assertIn("opening", results[0][1])
        self.assertIn("title", results[1][1])


class Posting(unittest.TestCase):
    def test_queue_is_ready(self):
        root = Path(__file__).parent.parent
        for file in [*root.glob("queue/*.json"), *root.glob("posted/*.json")]:
            board = json.loads(file.read_text(encoding="utf-8"))
            self.assertEqual(make_short.check(board), [], file.name)
            self.assertEqual(upload.details(board, "private")["status"]["privacyStatus"], "private")

    def test_bad_title_is_refused(self):
        with self.assertRaises(SystemExit):
            upload.details({"upload": {"title": "x" * 101}}, "public")


if __name__ == "__main__":
    unittest.main()
