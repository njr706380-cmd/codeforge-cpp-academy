"""Database setup (SQLAlchemy 2.x, SQLite)."""
from datetime import datetime, timezone

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, scoped_session, sessionmaker


class Base(DeclarativeBase):
    pass


db_session = scoped_session(sessionmaker(autoflush=False, expire_on_commit=False))


def utcnow():
    return datetime.now(timezone.utc)


def init_db(app):
    url = app.config["DATABASE_URL"]
    kwargs = {}
    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False, "timeout": 15}
    engine = create_engine(url, **kwargs)

    if url.startswith("sqlite"):
        @event.listens_for(engine, "connect")
        def _pragmas(dbapi_con, _rec):
            cur = dbapi_con.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.execute("PRAGMA journal_mode=WAL")
            cur.execute("PRAGMA busy_timeout=10000")
            cur.close()

    from app import models  # noqa: F401  (registers all tables)

    Base.metadata.create_all(engine)
    db_session.remove()
    db_session.configure(bind=engine)
    app.extensions["db_engine"] = engine

    @app.teardown_appcontext
    def _shutdown_session(_exc):
        db_session.remove()
