"""2.2, 2.6 파일 기반 SQLite에 연결하고 commit/rollback 차이를 확인하는 예제."""

import os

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


if __name__ == "__main__":
    try:
        run_demo()
    finally:
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)
