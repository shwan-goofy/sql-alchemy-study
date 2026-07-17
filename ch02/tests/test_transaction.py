"""Session의 commit/rollback 동작을 검증한다."""

import pytest

from ch02.database import build_engine, build_session_factory
from ch02.models import Base, Member


@pytest.fixture
def session_factory():
    engine = build_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    return build_session_factory(engine)


class TestTransaction:
    def test_commit_persists_data(self, session_factory) -> None:
        with session_factory() as session:
            session.add(Member(name="김철수", email="chulsoo@test.com"))
            session.commit()

        with session_factory() as session:
            assert session.query(Member).count() == 1

    def test_rollback_discards_data(self, session_factory) -> None:
        with session_factory() as session:
            session.add(Member(name="이영희", email="younghee@test.com"))
            session.rollback()

        with session_factory() as session:
            assert session.query(Member).count() == 0

    def test_unique_email_constraint(self, session_factory) -> None:
        with session_factory() as session:
            session.add(Member(name="김철수", email="dup@test.com"))
            session.commit()

        with session_factory() as second_session:
            second_session.add(Member(name="다른사람", email="dup@test.com"))
            with pytest.raises(Exception):
                second_session.commit()
