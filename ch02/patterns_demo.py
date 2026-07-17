"""자주 쓰는 패턴: FastAPI Depends용 세션 제너레이터, Core/ORM 연결 패턴 비교.

11장에서 FastAPI와 결합해 본격적으로 다루기 전에, 여기서는 그 원형만
간단히 만들어본다.
"""

import os

from sqlalchemy import text
from sqlalchemy.orm import Session

from ch02.database import build_engine, build_session_factory
from ch02.models import Base, Member

DB_FILE = "ch02_patterns_demo.db"


def get_db(session_factory) -> "Session":
    """FastAPI Depends()에 그대로 연결할 수 있는 세션 제너레이터의 원형.

    11장에서는 이 함수를 `Depends(get_db)`로 라우터에 주입해서 쓴다.
    지금은 아래처럼 직접 next()를 호출하거나 for문으로 순회해서 확인한다.
    """
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


def run_core_style(engine) -> None:
    """Core 레벨 연결 패턴: 로우 SQL을 직접 다룰 때 사용한다."""
    with engine.connect() as conn:
        conn.execute(text("INSERT INTO member (name, email) VALUES (:name, :email)"),
                     {"name": "박민수", "email": "minsu@test.com"})
        conn.commit()

        row = conn.execute(text("SELECT COUNT(*) FROM member")).scalar_one()
        print("[Core] member 테이블 행 수:", row)


def run_orm_style(session_factory) -> None:
    """ORM 레벨 연결 패턴: 매핑 클래스를 통해 객체 지향적으로 다룬다."""
    with session_factory() as session:
        session.add(Member(name="최지우", email="jiwoo@test.com"))
        session.commit()

        count = session.query(Member).count()
        print("[ORM] member 테이블 행 수:", count)


def run_depends_style(session_factory) -> None:
    """FastAPI Depends()가 내부적으로 하는 일을 제너레이터로 흉내낸다."""
    gen = get_db(session_factory)
    session = next(gen)  # FastAPI가 라우터 실행 전에 하는 일
    try:
        session.add(Member(name="정하늘", email="haneul@test.com"))
        session.commit()
        print("[Depends 원형] member 테이블 행 수:", session.query(Member).count())
    finally:
        # FastAPI가 응답을 반환한 뒤 finally 블록(=session.close())을 실행시켜주는 부분
        next(gen, None)


def run_demo() -> None:
    engine = build_engine(f"sqlite:///{DB_FILE}")
    Base.metadata.create_all(engine)
    session_factory = build_session_factory(engine)

    run_core_style(engine)
    run_orm_style(session_factory)
    run_depends_style(session_factory)


if __name__ == "__main__":
    try:
        run_demo()
    finally:
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)
