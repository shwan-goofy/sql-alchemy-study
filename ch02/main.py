"""2장 전체 데모 실행 진입점.

`uv run python -m ch02.main` 하나로 이 챕터의 예제를 처음부터 끝까지 실행한다.

1. 2.2, 2.6에서 다루는 commit/rollback 차이 데모 (파일 기반 SQLite `ch02_demo.db`)
2. `patterns_demo.py`의 Core 스타일 / ORM 스타일 / FastAPI Depends 원형 데모
   (파일 기반 SQLite `ch02_patterns_demo.db`)

두 데모는 서로 다른 DB 파일을 사용하므로 독립적으로 실행되며, 실행이 끝나면
둘 다 정리(삭제)한다.
"""

import os

from ch02 import patterns_demo
from ch02.database import build_engine, build_session_factory
from ch02.models import Base, Member

DB_FILE = "ch02_demo.db"


def run_demo() -> None:
    engine = build_engine(f"sqlite:///{DB_FILE}")
    Base.metadata.create_all(engine)
    SessionLocal = build_session_factory(engine)

    with SessionLocal() as session:
        session.add(Member(name="김철수", email="chulsoo@test.com"))
        session.commit()
        print("커밋 후 회원 수:", session.query(Member).count())

    with SessionLocal() as session:
        session.add(Member(name="이영희", email="younghee@test.com"))
        session.rollback()
        print("롤백 후 회원 수:", session.query(Member).count())


def _print_divider(title: str) -> None:
    print()
    print("=" * 60)
    print(title)
    print("=" * 60)


def run_all() -> None:
    """2장의 모든 데모(commit/rollback, Core/ORM/Depends 패턴)를 순서대로 실행한다."""
    _print_divider("[1/2] 2.2, 2.6 commit/rollback 데모 (main.run_demo)")
    try:
        run_demo()
    finally:
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)

    _print_divider("[2/2] 자주 쓰는 패턴: Core / ORM / Depends 데모 (patterns_demo.run_demo)")
    try:
        patterns_demo.run_demo()
    finally:
        if os.path.exists(patterns_demo.DB_FILE):
            os.remove(patterns_demo.DB_FILE)


if __name__ == "__main__":
    run_all()
