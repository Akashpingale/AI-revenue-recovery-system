from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker

from ..settings import database_url

_engine: Engine | None = None
_factory: sessionmaker[Session] | None = None


def is_postgres(engine: Engine | None = None) -> bool:
    eng = engine or get_engine()
    return eng.dialect.name.startswith("postgres")


def get_engine(url: str | None = None, echo: bool = False) -> Engine:
    global _engine, _factory
    if _engine is not None and url is None:
        return _engine
    target = url or database_url()
    kwargs: dict[str, Any] = {"echo": echo, "future": True}
    if target.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False, "timeout": 30}
    engine = create_engine(target, **kwargs)
    if target.startswith("sqlite"):

        @event.listens_for(engine, "connect")
        def _sqlite_pragmas(dbapi_conn, _rec):  # type: ignore[no-untyped-def]
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.execute("PRAGMA journal_mode=WAL")
            cur.execute("PRAGMA synchronous=NORMAL")
            cur.close()

    if url is None:
        _engine = engine
        _factory = sessionmaker(bind=engine, expire_on_commit=False, future=True)
    return engine


def get_session_factory() -> sessionmaker[Session]:
    global _factory
    if _factory is None:
        get_engine()
    assert _factory is not None
    return _factory


def reset_engine() -> None:
    global _engine, _factory
    if _engine is not None:
        _engine.dispose()
    _engine = None
    _factory = None


@contextmanager
def session_scope(merchant_id: str | None = None) -> Iterator[Session]:
    factory = get_session_factory()
    s = factory()
    try:
        if merchant_id and is_postgres(s.get_bind()):
            s.execute(text("SET LOCAL app.merchant_id = :m"), {"m": merchant_id})
        yield s
        s.commit()
    except Exception:
        s.rollback()
        raise
    finally:
        s.close()


@contextmanager
def read_session(merchant_id: str | None = None) -> Iterator[Session]:
    factory = get_session_factory()
    s = factory()
    try:
        if merchant_id and is_postgres(s.get_bind()):
            s.execute(text("SET LOCAL app.merchant_id = :m"), {"m": merchant_id})
        yield s
    finally:
        s.close()
