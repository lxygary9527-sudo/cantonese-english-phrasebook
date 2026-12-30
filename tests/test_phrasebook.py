import datetime
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import phrasebook


class PhrasebookTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.phrases = phrasebook.load_phrases()

    def test_data_loads_and_ids_unique(self):
        self.assertGreaterEqual(len(self.phrases), 60)
        ids = [p["id"] for p in self.phrases]
        self.assertEqual(len(ids), len(set(ids)))

    def test_categories_present(self):
        cats = phrasebook.categories(self.phrases)
        for expected in ("coffee-shop", "airport", "hotel", "emergencies", "bank"):
            self.assertIn(expected, cats)

    def test_filter_category(self):
        result = phrasebook.filter_category(self.phrases, "airport")
        self.assertTrue(result)
        self.assertTrue(all(p["category"] == "airport" for p in result))

    def test_search_english_and_chinese(self):
        self.assertTrue(phrasebook.search_phrases(self.phrases, "boarding"))
        self.assertTrue(phrasebook.search_phrases(self.phrases, "登机"))
        self.assertEqual(phrasebook.search_phrases(self.phrases, "zzzz-not-found"), [])

    def test_daily_is_stable_within_a_day(self):
        day = datetime.date(2026, 12, 14)
        first = phrasebook.daily_phrases(self.phrases, count=5, day=day)
        second = phrasebook.daily_phrases(self.phrases, count=5, day=day)
        self.assertEqual([p["id"] for p in first], [p["id"] for p in second])
        self.assertEqual(len(first), 5)

    def test_export_anki(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "cards.tsv"
            count = phrasebook.export_anki(self.phrases, output)
            lines = output.read_text(encoding="utf-8").strip().splitlines()
            self.assertEqual(count, len(self.phrases))
            self.assertEqual(len(lines), len(self.phrases))
            self.assertTrue(all(line.count("\t") == 2 for line in lines))

    def test_bank_category_has_eight_phrases(self):
        self.assertEqual(len(phrasebook.filter_category(self.phrases, "bank")), 8)
        self.assertEqual(len(self.phrases), 88)
        self.assertEqual(len(phrasebook.categories(self.phrases)), 11)

    def test_holiday_categories_have_eight_phrases_each(self):
        self.assertEqual(len(phrasebook.filter_category(self.phrases, "christmas")), 8)
        self.assertEqual(len(phrasebook.filter_category(self.phrases, "new-year")), 8)

    def test_generate_audio_calls_edge_tts_per_phrase(self):
        calls = []

        def fake_runner(cmd, check):
            calls.append(cmd)

        bank = phrasebook.filter_category(self.phrases, "bank")
        with tempfile.TemporaryDirectory() as tmp:
            count = phrasebook.generate_audio(bank, Path(tmp) / "audio", runner=fake_runner)
        self.assertEqual(count, 8)
        self.assertEqual(len(calls), 8)
        self.assertTrue(all(cmd[0] == "edge-tts" for cmd in calls))
        self.assertIn("I'd like to open an account.", calls[0])
        self.assertTrue(calls[0][-1].endswith("bank-001.mp3"))

    def test_quiz_counts_known(self):
        answers = iter(["", "y", "", "n"])
        known = phrasebook.run_quiz(
            self.phrases, count=2,
            input_fn=lambda prompt="": next(answers),
            print_fn=lambda *args: None,
        )
        self.assertEqual(known, 1)


if __name__ == "__main__":
    unittest.main()
