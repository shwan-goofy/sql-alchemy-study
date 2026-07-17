"""ch03 자주 쓰는 Session 패턴 검증."""

import pytest
from sqlalchemy.exc import IntegrityError

from ch03.database import build_engine, build_session_factory
from ch03.models import Base, Member


@pytest.fixture
def session_factory():
    engine = build_engine(echo=False)
    Base.metadata.create_all(engine)
    return build_session_factory(engine)


class TestTransactionalBlock:
    def test_session_begin_commits_on_success(self, session_factory) -> None:
        with session_factory() as session, session.begin():
            session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))

        with session_factory() as session:
            assert session.get(Member, 1) is not None

    def test_session_begin_rolls_back_on_exception(self, session_factory) -> None:
        with session_factory() as session, session.begin():
            session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))

        with pytest.raises(IntegrityError):
            with session_factory() as session, session.begin():
                session.add(Member(id=2, name="이영희", email="chulsoo@test.com"))

        with session_factory() as session:
            assert session.get(Member, 2) is None


class TestBulkAddAndExpireAll:
    def test_add_all_registers_multiple_objects(self, session_factory) -> None:
        with session_factory() as session:
            session.add_all(
                [
                    Member(id=10, name="박민수", email="minsoo@test.com"),
                    Member(id=11, name="최지우", email="jiwoo@test.com"),
                ]
            )
            session.commit()

            members = session.query(Member).filter(Member.id.in_([10, 11])).all()
            assert len(members) == 2

    def test_expire_all_forces_reload_from_db(self, session_factory) -> None:
        with session_factory() as session:
            session.add(Member(id=10, name="박민수", email="minsoo@test.com"))
            session.commit()

            member = session.get(Member, 10)
            assert member.name == "박민수"

            session.execute(
                Member.__table__.update().where(Member.id == 10).values(name="DB에서_직접수정")
            )

            # expire_all() 전에는 Identity Map에 남아있는 값(stale)을 그대로 본다.
            assert session.get(Member, 10).name == "박민수"

            session.expire_all()

            # expire_all() 후에는 다시 SELECT를 실행해서 최신 값을 가져온다.
            assert session.get(Member, 10).name == "DB에서_직접수정"
