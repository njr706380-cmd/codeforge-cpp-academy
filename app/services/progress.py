"""Learning progress: unlock rules, statistics, lesson completion."""
from sqlalchemy import desc, func, select
from sqlalchemy.exc import IntegrityError

from app.core.database import db_session, utcnow
from app.models import (Achievement, CodingSubmission, Lesson, LessonProgress, Quiz,
                        QuizAttempt, Stage)


def completed_lesson_ids(user_id):
    return set(db_session.scalars(
        select(LessonProgress.lesson_id).where(LessonProgress.user_id == user_id)))


def quiz_stats(user_id):
    """quiz_id -> {best, attempts, passed}."""
    if not user_id:
        return {}
    rows = db_session.execute(
        select(QuizAttempt.quiz_id, func.max(QuizAttempt.score_percent),
               func.count(QuizAttempt.id), func.max(QuizAttempt.passed))
        .where(QuizAttempt.user_id == user_id)
        .group_by(QuizAttempt.quiz_id)).all()
    return {qid: {"best": best, "attempts": n, "passed": bool(p)}
            for qid, best, n, p in rows}


def build_overview(user_id):
    """Everything the pages need. user_id=None gives the anonymous view.

    A stage is finished when all its lessons are completed AND its quiz
    (if it has one) has been passed. The next stage opens only then.
    """
    stages = db_session.scalars(select(Stage).order_by(Stage.order)).all()
    lessons = db_session.scalars(
        select(Lesson).order_by(Lesson.stage_id, Lesson.number)).all()
    by_stage = {}
    for les in lessons:
        by_stage.setdefault(les.stage_id, []).append(les)

    quizzes = {q.stage_id: q for q in db_session.scalars(select(Quiz))}
    qstats = quiz_stats(user_id)
    done = completed_lesson_ids(user_id) if user_id else set()

    out, prev_met, pending_quiz = [], True, None
    for st in stages:
        ls = by_stage.get(st.id, [])
        unlocked = bool(ls) and prev_met
        entries = []
        for i, les in enumerate(ls):
            prev_done = i == 0 or ls[i - 1].id in done
            is_done = les.id in done
            entries.append({
                "lesson": les,
                "done": is_done,
                "unlocked": (unlocked and prev_done) or is_done,
            })

        quiz = quizzes.get(st.id)
        qs = qstats.get(quiz.id) if quiz else None
        quiz_passed = bool(qs and qs["passed"])
        lessons_done = bool(ls) and all(e["done"] for e in entries)
        met = lessons_done and (quiz is None or quiz_passed)

        quiz_info = None
        if quiz is not None:
            quiz_info = {
                "quiz": quiz,
                "unlocked": unlocked and lessons_done,
                "passed": quiz_passed,
                "best": qs["best"] if qs else None,
                "attempts": qs["attempts"] if qs else 0,
            }
            if quiz_info["unlocked"] and not quiz_passed and pending_quiz is None:
                pending_quiz = {"stage_no": st.number, "quiz": quiz}

        if not ls:
            status = "soon"
        elif not unlocked:
            status = "locked"
        elif met:
            status = "completed"
        else:
            status = "open"

        out.append({
            "stage": st,
            "lessons": entries,
            "status": status,
            "total": len(ls),
            "done_count": sum(1 for e in entries if e["done"]),
            "quiz": quiz_info,
        })
        prev_met = met

    total = len(lessons)
    all_ids = {les.id for les in lessons}
    completed = len(done & all_ids)

    next_lesson = None
    for s in out:
        for e in s["lessons"]:
            if e["unlocked"] and not e["done"]:
                next_lesson = {"stage_no": s["stage"].number, "lesson": e["lesson"]}
                break
        if next_lesson:
            break

    current = next((s for s in out if s["status"] == "open"), None)
    if current is None:
        current = next((s for s in reversed(out) if s["status"] == "completed"), None)

    last_lesson, quizzes_passed, achievements, challenges_passed = None, 0, [], 0
    if user_id:
        row = db_session.execute(
            select(Lesson, Stage.order, LessonProgress.completed_at)
            .join(LessonProgress, LessonProgress.lesson_id == Lesson.id)
            .join(Stage, Stage.id == Lesson.stage_id)
            .where(LessonProgress.user_id == user_id)
            .order_by(desc(LessonProgress.completed_at), desc(LessonProgress.id))
            .limit(1)).first()
        if row:
            last_lesson = {"lesson": row[0], "stage_no": row[1], "at": row[2]}
        quizzes_passed = db_session.scalar(
            select(func.count(func.distinct(QuizAttempt.quiz_id))).where(
                QuizAttempt.user_id == user_id, QuizAttempt.passed.is_(True))) or 0
        challenges_passed = db_session.scalar(
            select(func.count(func.distinct(CodingSubmission.challenge_id))).where(
                CodingSubmission.user_id == user_id,
                CodingSubmission.passed.is_(True))) or 0
        achievements = db_session.scalars(
            select(Achievement).where(Achievement.user_id == user_id)
            .order_by(desc(Achievement.earned_at), desc(Achievement.id))).all()

    return {
        "stages": out,
        "total": total,
        "completed": completed,
        "percent": (completed * 100 // total) if total else 0,
        "next_lesson": next_lesson,
        "pending_quiz": pending_quiz,
        "current_stage": current,
        "last_lesson": last_lesson,
        "quizzes_passed": quizzes_passed,
        "challenges_passed": challenges_passed,
        "achievements": achievements,
    }


def complete_lesson(user, lesson_id):
    """Returns 'ok', 'already', 'locked' or 'missing'. Safe to call repeatedly."""
    overview = build_overview(user.id)
    for s in overview["stages"]:
        for e in s["lessons"]:
            if e["lesson"].id != lesson_id:
                continue
            if e["done"]:
                return "already"
            if not e["unlocked"]:
                return "locked"
            db_session.add(LessonProgress(user_id=user.id, lesson_id=lesson_id))
            user.last_learning_at = utcnow()
            try:
                db_session.commit()
            except IntegrityError:
                db_session.rollback()
                return "already"
            return "ok"
    return "missing"
