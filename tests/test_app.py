"""Flask 路由冒烟测试。"""

import json
import unittest
from pathlib import Path

from app import app

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


class AppSmokeTest(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True, SECRET_KEY="test-secret")
        self.client = app.test_client()

    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Python 程序设计", response.get_data(as_text=True))

    def test_chapter_page(self):
        response = self.client.get("/chapter/8")
        self.assertEqual(response.status_code, 200)
        self.assertIn("异常处理与调试", response.get_data(as_text=True))

    def test_missing_chapter(self):
        response = self.client.get("/chapter/99")
        self.assertEqual(response.status_code, 404)

    def test_graph_and_search(self):
        self.assertEqual(self.client.get("/graph").status_code, 200)
        self.assertEqual(self.client.get("/search?q=生成器").status_code, 200)

    def test_exercise_scoring(self):
        questions = load("exercises.json")["chapters"]["1"]
        answers = {}
        for question in questions:
            answers[question["id"]] = (
                question["answer"] if question["type"] == "single" else question["answer"][0]
            )
        response = self.client.post("/chapter/1/exercises", data=answers)
        self.assertEqual(response.status_code, 200)
        self.assertIn("答对 4 / 4 题", response.get_data(as_text=True))

    def test_comprehensive_scoring(self):
        questions = load("comprehensive.json")["questions"]
        answers = {question["id"]: question["answer"] for question in questions}
        response = self.client.post("/comprehensive", data=answers)
        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn("100", text)
        self.assertIn("答对 20 / 20 题", text)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["chapters"], 16)


if __name__ == "__main__":
    unittest.main()
