from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Boolean, Text, ForeignKey, DateTime
from app.core.database import Base, utcnow

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(64), index=True, unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    progress: Mapped[int] = mapped_column(Integer, default=0)
    
    # العلاقات
    lesson_progress: Mapped[list["LessonProgress"]] = relationship(back_populates="user", lazy=True)
    quiz_attempts: Mapped[list["QuizAttempt"]] = relationship(back_populates="user", lazy=True)
    coding_submissions: Mapped[list["CodingSubmission"]] = relationship(back_populates="user", lazy=True)
    achievements: Mapped[list["UserAchievement"]] = relationship(back_populates="user", lazy=True)

    @property
    def is_authenticated(self): return True
    @property
    def is_active(self): return True
    @property
    def is_anonymous(self): return False
    def get_id(self): return str(self.id)

class Stage(Base):
    __tablename__ = 'stages'
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=True)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title_ar: Mapped[str] = mapped_column(String(128), nullable=False)
    title_en: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    order: Mapped[int] = mapped_column(Integer, default=1)
    
    lessons: Mapped[list["Lesson"]] = relationship(back_populates="stage", lazy=True, order_by='Lesson.order')

class Lesson(Base):
    __tablename__ = 'lessons'
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=True)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    stage_id: Mapped[int] = mapped_column(Integer, ForeignKey('stages.id'), nullable=False)
    title_ar: Mapped[str] = mapped_column(String(128), nullable=False)
    title_en: Mapped[str] = mapped_column(String(128), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    order: Mapped[int] = mapped_column(Integer, default=1)
    
    stage: Mapped["Stage"] = relationship(back_populates="lessons")
    progress: Mapped[list["LessonProgress"]] = relationship(back_populates="lesson", lazy=True)
    quizzes: Mapped[list["Quiz"]] = relationship(back_populates="lesson", lazy=True)

# تم استخدام اسم LessonProgress ليتوافق مع الكود القديم
class LessonProgress(Base):
    __tablename__ = 'lesson_progress'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    lesson_id: Mapped[int] = mapped_column(Integer, ForeignKey('lessons.id'), nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    user: Mapped["User"] = relationship(back_populates="lesson_progress")
    lesson: Mapped["Lesson"] = relationship(back_populates="progress")

class Quiz(Base):
    __tablename__ = 'quizzes'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    lesson_id: Mapped[int] = mapped_column(Integer, ForeignKey('lessons.id'))
    title: Mapped[str] = mapped_column(String(128))
    
    lesson: Mapped["Lesson"] = relationship(back_populates="quizzes")
    questions: Mapped[list["QuizQuestion"]] = relationship(back_populates="quiz", lazy=True)
    attempts: Mapped[list["QuizAttempt"]] = relationship(back_populates="quiz", lazy=True)

class QuizQuestion(Base):
    __tablename__ = 'quiz_questions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    quiz_id: Mapped[int] = mapped_column(Integer, ForeignKey('quizzes.id'))
    question_text: Mapped[str] = mapped_column(Text)
    option_a: Mapped[str] = mapped_column(String(255))
    option_b: Mapped[str] = mapped_column(String(255))
    option_c: Mapped[str] = mapped_column(String(255))
    option_d: Mapped[str] = mapped_column(String(255))
    correct_option: Mapped[str] = mapped_column(String(1))
    
    quiz: Mapped["Quiz"] = relationship(back_populates="questions")

class QuizAttempt(Base):
    __tablename__ = 'quiz_attempts'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    quiz_id: Mapped[int] = mapped_column(Integer, ForeignKey('quizzes.id'))
    score: Mapped[int] = mapped_column(Integer)
    attempted_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    user: Mapped["User"] = relationship(back_populates="quiz_attempts")
    quiz: Mapped["Quiz"] = relationship(back_populates="attempts")

class Course(Base):
    __tablename__ = 'courses'
    slug: Mapped[str] = mapped_column(String(128), unique=True, nullable=True)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(128))
    description: Mapped[str] = mapped_column(Text, nullable=True)

class CodingChallenge(Base):
    __tablename__ = 'coding_challenges'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(128))
    description: Mapped[str] = mapped_column(Text)
    initial_code: Mapped[str] = mapped_column(Text)
    expected_output: Mapped[str] = mapped_column(Text)
    
    submissions: Mapped[list["CodingSubmission"]] = relationship(back_populates="challenge", lazy=True)
    test_cases: Mapped[list["TestCase"]] = relationship(back_populates="challenge", lazy=True)

class CodingSubmission(Base):
    __tablename__ = 'coding_submissions'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    challenge_id: Mapped[int] = mapped_column(Integer, ForeignKey('coding_challenges.id'))
    code: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20))
    submitted_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    user: Mapped["User"] = relationship(back_populates="coding_submissions")
    challenge: Mapped["CodingChallenge"] = relationship(back_populates="submissions")

class TestCase(Base):
    __tablename__ = 'test_cases'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    challenge_id: Mapped[int] = mapped_column(Integer, ForeignKey('coding_challenges.id'))
    input_data: Mapped[str] = mapped_column(Text, nullable=True)
    expected_output: Mapped[str] = mapped_column(Text)
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False)
    
    challenge: Mapped["CodingChallenge"] = relationship(back_populates="test_cases")

class Achievement(Base):
    __tablename__ = 'achievements'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(128))
    description: Mapped[str] = mapped_column(Text)
    icon: Mapped[str] = mapped_column(String(50))
    xp_reward: Mapped[int] = mapped_column(Integer, default=0)
    
    user_achievements: Mapped[list["UserAchievement"]] = relationship(back_populates="achievement", lazy=True)

class UserAchievement(Base):
    __tablename__ = 'user_achievements'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    achievement_id: Mapped[int] = mapped_column(Integer, ForeignKey('achievements.id'))
    unlocked_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    
    user: Mapped["User"] = relationship(back_populates="achievements")
    achievement: Mapped["Achievement"] = relationship(back_populates="user_achievements")

class Note(Base):
    __tablename__ = 'notes'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    lesson_id: Mapped[int] = mapped_column(Integer, ForeignKey('lessons.id'))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

class Bookmark(Base):
    __tablename__ = 'bookmarks'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    lesson_id: Mapped[int] = mapped_column(Integer, ForeignKey('lessons.id'))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

class UserSettings(Base):
    __tablename__ = 'user_settings'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    theme: Mapped[str] = mapped_column(String(20), default='dark')
    language: Mapped[str] = mapped_column(String(5), default='ar')
    font_size: Mapped[int] = mapped_column(Integer, default=16)

class Setting(Base):
    __tablename__ = 'settings'
    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    value: Mapped[str] = mapped_column(String(255))

class AIChatHistory(Base):
    __tablename__ = 'ai_chat_history'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), nullable=False)
    lesson_id: Mapped[int] = mapped_column(Integer, ForeignKey('lessons.id'), nullable=False)
    role: Mapped[str] = mapped_column(String(20))
    message: Mapped[str] = mapped_column(Text)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

class StudentProfile(Base):
    __tablename__ = 'student_profiles'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), unique=True, nullable=False)
    xp: Mapped[int] = mapped_column(Integer, default=0)
    code_level: Mapped[int] = mapped_column(Integer, default=0)
    independence_level: Mapped[int] = mapped_column(Integer, default=100)
    total_hints_used: Mapped[int] = mapped_column(Integer, default=0)
    time_spent_minutes: Mapped[int] = mapped_column(Integer, default=0)
    weak_concepts: Mapped[str] = mapped_column(Text, default="")
    completed_lessons: Mapped[int] = mapped_column(Integer, default=0)
    unlocked_level: Mapped[int] = mapped_column(Integer, default=1)

class ContentAnalytic(Base):
    __tablename__ = 'content_analytics'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    concept_name: Mapped[str] = mapped_column(String(128))
    question_text: Mapped[str] = mapped_column(Text, nullable=True)
    error_type: Mapped[str] = mapped_column(String(50), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
