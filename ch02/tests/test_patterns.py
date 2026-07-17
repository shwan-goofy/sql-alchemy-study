"""자주 쓰는 패턴(Core 연결, ORM 세션, Depends 원형)이 각각 잘 동작하는지 검증한다."""

import pytest

from ch02.database import build_engine, build_session_factory
from ch02.models import Base, Member
from ch02.patterns_demo import get_db, run_core_style, run_orm_style


@pytest.fixture
def engine():
    engine = build_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    return engine


@pytest.fixture
def session_factory(engine):
    return build_session_factory(engine)


class TestPatterns:
    def test_core_style_inserts_row(self, engine) -> None:
        run_core_style(engine)

        with engine.connect() as conn:
            from sqlalchemy import text

            count = conn.execute(text("SELECT COUNT(*) FROM member")).scalar_one()
            assert count == 1

    def test_orm_style_inserts_row(self, session_factory) -> None:
        run_orm_style(session_factory)

        with session_factory() as session:
            assert session.query(Member).count() == 1

    def test_get_db_yields_usable_session_and_closes(self, session_factory) -> None:
        gen = get_db(session_factory)
        session = next(gen)

        session.add(Member(name="테스트유저", email="test_user@test.com"))
        session.commit()
        assert session.query(Member).count() == 1

        # finally 블록(session.close())까지 실행되어 제너레이터가 종료된다
        with pytest.raises(StopIteration):
            next(gen)
