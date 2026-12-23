from datetime import date
import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import matplotlib
import matplotlib.pyplot as plt
from pydantic import BaseModel

matplotlib.use("Agg")


class CheckRequest(BaseModel):
    lesson_id: str
    answers: list[str]


app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
def serve_index():
    return FileResponse("templates/index.html")


@app.get("/lesson/{lesson_id}")
def serve_lesson(lesson_id: str):
    return FileResponse("templates/lesson.html")


@app.get("/api/main")
def get_main():
    try:
        with open("data.json", "r", encoding="utf-8") as file:
            data = json.load(file)
            res = []
            for k, v in data.items():
                if v["status"] == "completed":
                    res.append(v["id"])

            today = date.today()
            exam_day = date(today.year, 6, 1)
            if exam_day < today:
                exam_day = date(today.year + 1, 6, 1)
            days_left = (exam_day - today).days

            return {
                "status": 200,
                "days_left": days_left,
                "lessons": res,
                "all_lessons": list(data.values()),
            }
    except BaseException:
        raise HTTPException(status_code=500)


@app.get("/api/lesson/{lesson_id}")
def get_lesson(lesson_id: str):
    try:
        with open("data.json", "r", encoding="utf-8") as file:
            data = json.load(file)
            ok = False
            for k, v in data.items():
                if v["id"] == lesson_id:
                    res = v
                    is_completed = v["status"]
                    ok = True
                    break
            if not ok:
                raise HTTPException(status_code=404)
            return {
                "status": 200,
                "lesson": res,
                "is_completed": True if is_completed == "completed" else False,
            }
    except BaseException:
        raise HTTPException(status_code=500)

@app.post("/api/check")
def check_answers(answers: CheckRequest):
    try:
        with open("data.json", "r", encoding="utf-8") as file:
            data = json.load(file)
            ok = False
            for k, v in data.items():
                if v["id"] == answers.lesson_id:
                    answer = v["answers"]
                    ok = True
                    break
            if not ok:
                raise HTTPException(status_code=404)
            res = []
            for c, a in zip(answers.answers, answer):
                if c.strip().lower() == a:
                    res.append(True)
                else:
                    res.append(False)
            return {"status": 200, "result": res}
    except BaseException:
        raise HTTPException(status_code=500)

@app.post("/api/toggle/{lesson_id}")
def toggle_lesson(lesson_id: str):
    try:
        with open("data.json", "r", encoding="utf-8") as file:
            data = json.load(file)
            ok = False
            for k, v in data.items():
                if v["id"] == lesson_id:
                    data[k]["status"] = "completed" if v["status"] == "not completed" else "not completed"
                    ok = True
                    break
            if ok:
                with open("data.json", "w", encoding="utf-8") as file:
                    json.dump(data, file, ensure_ascii=False, indent=2)
                return {"status": 201}
            raise HTTPException(status_code=404)
    except BaseException:
        raise HTTPException(status_code=500)

@app.get("/api/chart")
def create_graphyc():
    with open("data.json", "r", encoding="utf-8") as file:
        data = json.load(file)
        m, n = 0, 0
        for k, v in data.items():
            if v["status"] == "completed":
                m += 1
            n += 1
        n -= m

    plt.pie(
        [m, n],
        labels=["Выполнено", "Осталось"],
        autopct="%1.0f%%",
        startangle=90
    )
    plt.title("Прогресс")
    plt.savefig("progress.png", dpi=150, bbox_inches="tight")
    plt.close()
    return FileResponse("progress.png")