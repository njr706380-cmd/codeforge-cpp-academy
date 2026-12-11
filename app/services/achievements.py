"""Achievements are awarded automatically and only once per user."""
from sqlalchemy.exc import IntegrityError

from app.core.database import db_session
from app.models import Achievement
from app.services.progress import build_overview


def check_achievements(user, quiz_percent=None):
    """Awards every achievement the user now qualifies for.

    Returns the list of titles earned just now (empty if none).
    """
    ov = build_overview(user.id)
    have = {a.code for a in ov["achievements"]}
    new = []

    def give(code, title):
        if code in have:
            return
        db_session.add(Achievement(user_id=user.id, code=code, title=title))
        try:
            db_session.commit()
        except IntegrityError:
            db_session.rollback()
            return
        have.add(code)
        new.append(title)

    if ov["completed"] >= 1:
        give("first_lesson", "أول درس: بداية الرحلة")
    if ov["completed"] >= 5:
        give("five_lessons", "خمسة دروس مكتملة")
    if ov["completed"] >= 10:
        give("ten_lessons", "عشرة دروس مكتملة")
    if ov["quizzes_passed"] >= 1:
        give("first_quiz", "أول اختبار ناجح")
    if quiz_percent == 100:
        give("perfect_quiz", "علامة كاملة في اختبار")
    if ov["challenges_passed"] >= 1:
        give("first_challenge", "أول تحدٍّ برمجي")
    if ov["challenges_passed"] >= 5:
        give("five_challenges", "خمسة تحديات برمجية")
    for s in ov["stages"]:
        if s["status"] == "completed":
            n = s["stage"].number
            give(f"stage_{n}_done", f"أنهيت المرحلة {n:02d}: {s['stage'].title_ar}")
    return new
