"""Python 程序设计课程网站 —— Flask 应用入口。

运行方式：
    python app.py
或：
    flask --app app run --debug
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

from flask import Flask, abort, render_template, request, session

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def load_json(filename: str) -> dict:
    with (DATA_DIR / filename).open(encoding="utf-8") as handle:
        return json.load(handle)


SITE = load_json("site.json")
STATS = load_json("site_stats.json")
CHAPTERS = load_json("chapters.json")
EXERCISES = load_json("exercises.json")["chapters"]
COMPREHENSIVE = load_json("comprehensive.json")

CHAPTER_BY_ID = {chapter["id"]: chapter for chapter in CHAPTERS}
CHAPTER_BY_CODE = {chapter["code"]: chapter for chapter in CHAPTERS}

CASES = []
for case in load_json("cases.json")["cases"]:
    linked = CHAPTER_BY_ID.get(case["chapter"], {})
    CASES.append(
        {
            **case,
            "chapter_title": linked.get("title", ""),
            "chapter_num": linked.get("num_text", ""),
            "code_text": "\n".join(case["code"]),
            "output_text": "\n".join(case.get("output", [])),
        }
    )

app = Flask(__name__)
app.secret_key = os.environ.get("COURSE_SECRET", "python-course-site-dev-secret")
app.json.ensure_ascii = False


def normalize_text(value: str) -> str:
    """忽略空白与大小写，便于填空题判分。"""
    return re.sub(r"\s+", "", str(value)).strip().lower()


def grade_questions(questions: list[dict], form) -> dict:
    """对一组题目判分，返回逐题结果与总分。"""
    details: list[dict] = []
    score = 0
    for question in questions:
        raw = (form.get(question["id"]) or "").strip()
        if question["type"] == "single":
            is_correct = raw == question["answer"]
            correct_text = question["options"].get(question["answer"], "")
        else:
            accepted = [normalize_text(item) for item in question["answer"]]
            is_correct = bool(raw) and normalize_text(raw) in accepted
            correct_text = question["answer"][0]

        if is_correct:
            score += 1

        details.append(
            {
                **question,
                "raw": raw,
                "ok": is_correct,
                "state": "ok" if is_correct else "bad",
                "verdict": "回答正确" if is_correct else "需要复习",
                "correct_text": correct_text,
            }
        )

    total = len(questions)
    percent = round(score / total * 100) if total else 0
    passed = percent >= 60
    return {
        "details": details,
        "score": score,
        "total": total,
        "percent": percent,
        "passed": passed,
        "state": "ok" if passed else "bad",
        "state_text": "达到通过线，继续保持。" if passed else "建议复习错题所在章节后再次作答。",
    }


def saved_scores() -> dict[str, int]:
    return dict(session.get("scores", {}))


def remember_score(chapter_id: int, percent: int) -> None:
    scores = saved_scores()
    key = str(chapter_id)
    scores[key] = max(scores.get(key, 0), percent)
    session["scores"] = scores


@app.context_processor
def inject_globals() -> dict:
    return {
        "site": SITE,
        "stats": STATS,
        "chapters": CHAPTERS,
        "scores": saved_scores(),
    }


@app.get("/health")
def health():
    return {"status": "ok", "chapters": len(CHAPTERS)}


@app.get("/")
def index():
    scores = saved_scores()
    chapter_view = [
        {**chapter, "best": scores.get(str(chapter["id"]), 0)}
        for chapter in CHAPTERS
    ]
    next_chapter = next(
        (chapter for chapter in chapter_view if chapter["best"] == 0),
        chapter_view[0],
    )

    level_names = {1: "入门", 2: "基础", 3: "进阶", 4: "高级"}
    stages = []
    for level in (1, 2, 3, 4):
        items = [chapter for chapter in chapter_view if chapter["level"] == level]
        stages.append(
            {
                "level": level,
                "no": f"{level:02d}",
                "name": level_names[level],
                "chapters": items,
                "count": len(items),
                "hours": sum(chapter["hours"] for chapter in items),
            }
        )

    return render_template(
        "index.html",
        active="home",
        chapters=chapter_view,
        stages=stages,
        featured_cases=CASES[:3],
        next_chapter=next_chapter,
        completed=len(scores),
    )


@app.get("/chapter/<int:cid>")
def chapter(cid: int):
    item = CHAPTER_BY_ID.get(cid)
    if item is None:
        abort(404)
    previous = CHAPTER_BY_ID.get(cid - 1)
    following = CHAPTER_BY_ID.get(cid + 1)
    return render_template(
        "chapter.html",
        active="chapters",
        ch=item,
        prev_ch=previous,
        next_ch=following,
        best_score=saved_scores().get(str(cid), 0),
    )


@app.route("/chapter/<int:cid>/exercises", methods=["GET", "POST"])
def exercises(cid: int):
    item = CHAPTER_BY_ID.get(cid)
    if item is None:
        abort(404)

    questions = EXERCISES.get(str(cid), [])
    questions_view = [
        {
            **question,
            "no": index + 1,
            "type_label": "单选题" if question["type"] == "single" else "填空题",
        }
        for index, question in enumerate(questions)
    ]
    result = None
    if request.method == "POST":
        result = grade_questions(questions_view, request.form)
        remember_score(cid, result["percent"])
        items = result["details"]
    else:
        items = [
            {
                **question,
                "raw": "",
                "ok": False,
                "state": "",
                "verdict": "",
                "correct_text": "",
            }
            for question in questions_view
        ]

    return render_template(
        "exercises.html",
        active="chapters",
        ch=item,
        items=items,
        item_count=len(items),
        graded=result is not None,
        result=result,
        best_score=saved_scores().get(str(cid), 0),
    )


@app.route("/comprehensive", methods=["GET", "POST"])
def comprehensive():
    questions = COMPREHENSIVE["questions"]
    questions_view = [
        {**question, "no": index + 1, "type": "single"}
        for index, question in enumerate(questions)
    ]
    result = None
    if request.method == "POST":
        result = grade_questions(questions_view, request.form)
        best = session.get("comprehensive_best", 0)
        session["comprehensive_best"] = max(best, result["percent"])
        items = result["details"]
    else:
        items = [
            {
                **question,
                "raw": "",
                "ok": False,
                "state": "",
                "verdict": "",
                "correct_text": "",
            }
            for question in questions_view
        ]

    return render_template(
        "comprehensive.html",
        active="quiz",
        quiz=COMPREHENSIVE,
        items=items,
        item_count=len(items),
        graded=result is not None,
        quiz_active="0" if result is not None else "1",
        total_points=len(items) * COMPREHENSIVE["points_per_question"],
        points_per_question=COMPREHENSIVE["points_per_question"],
        result=result,
        best_score=session.get("comprehensive_best", 0),
    )


@app.get("/graph")
def graph():
    domain = (request.args.get("domain") or "").strip().upper()
    chapter_item = CHAPTER_BY_CODE.get(domain)
    return render_template(
        "graph.html",
        active="graph",
        domain=domain if chapter_item else "",
        domain_chapter=chapter_item,
    )


@app.get("/cases")
def cases():
    return render_template(
        "cases.html",
        active="cases",
        cases=CASES,
        case_count=len(CASES),
    )


@app.get("/search")
def search():
    keyword = (request.args.get("q") or "").strip()
    results: list[dict] = []

    if keyword:
        lowered = keyword.lower()
        for chapter_item in CHAPTERS:
            matches: list[dict] = []
            haystack = f"{chapter_item['title']} {chapter_item['en']} {chapter_item['intro']}".lower()
            if lowered in haystack:
                matches.append({"label": chapter_item["title"], "kind": "章节", "anchor": ""})

            for module in chapter_item["modules"]:
                if lowered in f"{module['name']} {module['en']}".lower():
                    matches.append({"label": module["name"], "kind": "模块", "anchor": ""})
                for point in module["points"]:
                    if lowered in f"{point['name']} {point['en']} {point['desc']}".lower():
                        matches.append({"label": point["name"], "kind": "知识点", "anchor": ""})

            if matches:
                results.append(
                    {
                        "chapter": chapter_item,
                        "matches": matches[:6],
                        "count": len(matches),
                    }
                )

    return render_template(
        "search.html",
        active="",
        keyword=keyword,
        results=results,
        result_count=len(results),
    )


@app.errorhandler(404)
def not_found(error):
    return (
        render_template(
            "error.html",
            active="",
            code=404,
            title="页面走丢了",
            message="你访问的章节或页面不存在，可以回到首页重新选择。",
        ),
        404,
    )


@app.errorhandler(500)
def server_error(error):
    return (
        render_template(
            "error.html",
            active="",
            code=500,
            title="服务器开小差了",
            message="请稍后重试，或回到首页继续浏览课程内容。",
        ),
        500,
    )


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
