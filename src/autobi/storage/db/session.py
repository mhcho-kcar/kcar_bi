"""DB 엔진/세션 팩토리. 접속 정보는 환경변수 DATABASE_URL 에서만 읽는다(코드에 비밀값 금지)."""

from __future__ import annotations

import os

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker


def get_database_url() -> str:
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL 환경변수가 설정되지 않았다 (.env.example 참조)")
    return url


def make_engine(url: str | None = None) -> Engine:
    return create_engine(url or get_database_url(), future=True)


def make_session_factory(engine: Engine | None = None) -> sessionmaker[Session]:
    return sessionmaker(engine or make_engine(), expire_on_commit=False)
