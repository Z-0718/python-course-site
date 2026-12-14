"""数据完整性测试：不依赖 Flask，可单独运行。"""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


class DataIntegrityTest(unittest.TestCase):
    def test_chapters(self):
        chapters = load("chapters.json")
        self.assertEqual(len(chapters), 16)
        self.assertEqual([c["id"] for c in chapters], list(range(1, 17)))
        for chapter in chapters:
            self.assertTrue(chapter["modules"], chapter["title"])
            self.assertGreater(chapter["concept_count"], 0)
            self.assertTrue(chapter["goals"])
            self.assertTrue(chapter["example"]["code"])

    def test_exercises(self):
        exercises = load("exercises.json")["chapters"]
        ids = set()
        for chapter_id in range(1, 17):
            questions = exercises[str(chapter_id)]
            self.assertEqual(len(questions), 4)
            for question in questions:
                self.assertNotIn(question["id"], ids)
                ids.add(question["id"])
                self.assertIn(question["type"], {"single", "fill"})
                if question["type"] == "single":
                    self.assertEqual(len(question["options"]), 4)
                    self.assertIn(question["answer"], question["options"])
                else:
                    self.assertTrue(question["answer"])
                self.assertTrue(question["explain"])

    def test_comprehensive(self):
        quiz = load("comprehensive.json")
        self.assertEqual(len(quiz["questions"]), 20)
        for question in quiz["questions"]:
            self.assertIn(question["answer"], question["options"])
            self.assertTrue(question["explain"])

    def test_stats(self):
        stats = load("site_stats.json")
        self.assertEqual(stats["chapters"], 16)
        self.assertEqual(stats["concepts"], 382)
        self.assertEqual(stats["relations"], 1032)
        self.assertEqual(stats["exercises"], 64)


if __name__ == "__main__":
    unittest.main()
