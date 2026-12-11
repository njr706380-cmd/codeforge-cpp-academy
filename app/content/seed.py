"""Idempotent sync of curriculum content (lessons and quizzes) into the DB."""
import json

from sqlalchemy import select

from app.content.challenges import CHALLENGES
from app.content.curriculum import STAGES
from app.content.lessons import LESSONS
from app.content.quizzes import QUIZZES
from app.core.database import db_session
from app.models import (CodingChallenge, Course, Lesson, Quiz, QuizQuestion,
                        Stage)

COURSE_SLUG = "cpp"


def _sync_quiz(stage, spec):
    quiz = db_session.scalar(select(Quiz).where(Quiz.stage_id == stage.id))
    if quiz is None:
        quiz = Quiz(stage_id=stage.id, title=spec["title"])
        db_session.add(quiz)
        db_session.flush()
    else:
        quiz.title = spec["title"]

    existing = {q.position: q for q in db_session.scalars(
        select(QuizQuestion).where(QuizQuestion.quiz_id == quiz.id))}
    for pos, item in enumerate(spec["questions"], start=1):
        values = dict(
            kind=item["kind"], prompt=item["prompt"], code=item.get("code"),
            options_json=json.dumps(item["options"], ensure_ascii=False),
            correct_json=json.dumps(item["correct"]),
            explanation=item["explanation"])
        row = existing.pop(pos, None)
        if row is None:
            db_session.add(QuizQuestion(quiz_id=quiz.id, position=pos, **values))
        else:
            for key, value in values.items():
                setattr(row, key, value)
    for leftover in existing.values():
        db_session.delete(leftover)


def _sync_challenges():
    stages = {s.number: s for s in db_session.scalars(select(Stage))}
    for spec in CHALLENGES:
        stage = stages.get(spec["stage"])
        lesson = db_session.scalar(select(Lesson).where(
            Lesson.stage_id == stage.id, Lesson.number == spec["lesson"])) if stage else None
        assert lesson is not None, f"challenge refers to a missing lesson: {spec['title']}"
        first = spec["tests"][0]
        values = dict(prompt=spec["prompt"], starter_code=spec["starter"],
                      expected_output=first["expected"], stdin_text=first["stdin"] or None)
        row = db_session.scalar(select(CodingChallenge).where(
            CodingChallenge.lesson_id == lesson.id, CodingChallenge.title == spec["title"]))
        if row is None:
            db_session.add(CodingChallenge(lesson_id=lesson.id, title=spec["title"], **values))
        else:
            for key, value in values.items():
                setattr(row, key, value)


def sync_content():
    course = db_session.scalar(select(Course).where(Course.slug == COURSE_SLUG))
    if course is None:
        course = Course(slug=COURSE_SLUG, title_ar="تعلّم لغة C++", title_en="Learn C++")
        db_session.add(course)
        db_session.flush()

    existing = {s.number: s for s in db_session.scalars(
        select(Stage).where(Stage.course_id == course.id))}

    for number, title_ar, title_en in STAGES:
        stage = existing.get(number)
        if stage is None:
            stage = Stage(course_id=course.id, number=number,
                          title_ar=title_ar, title_en=title_en)
            db_session.add(stage)
            db_session.flush()
        else:
            stage.title_ar, stage.title_en = title_ar, title_en

        for item in LESSONS.get(number, []):
            body = json.dumps(item["body"], ensure_ascii=False)
            lesson = db_session.scalar(select(Lesson).where(
                Lesson.stage_id == stage.id, Lesson.number == item["number"]))
            if lesson is None:
                db_session.add(Lesson(
                    stage_id=stage.id, number=item["number"],
                    title_ar=item["title_ar"], title_en=item["title_en"], body=body))
            else:
                lesson.title_ar = item["title_ar"]
                lesson.title_en = item["title_en"]
                lesson.body = body

        if number in QUIZZES:
            _sync_quiz(stage, QUIZZES[number])
    db_session.flush()
    _sync_challenges()
    db_session.commit()
