"""ch03 Session/Identity Map 관련 예제 검증."""

import pytest
from sqlalchemy import inspect

from ch03.database import build_engine, build_session_factory
from ch03.models import Base, Member


@pytest.fixture
def session_factory():
    engine = build_engine(echo=False)
    Base.metadata.create_all(engine)
    return build_session_factory(engine)


class TestIdentityMap:
    def test_same_pk_returns_same_object_within_session(self, session_factory) -> None:
        with session_factory() as session:
            session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))
            session.commit()

            member1 = session.get(Member, 1)
            member2 = session.get(Member, 1)

            assert member1 is member2

    def test_different_session_returns_different_object(self, session_factory) -> None:
        with session_factory() as session:
            session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))
            session.commit()
            member1 = session.get(Member, 1)

        with session_factory() as other_session:
            member2 = other_session.get(Member, 1)

            assert member1 is not member2
            assert member1.id == member2.id


class TestLifecycle:
    def test_transient_state(self) -> None:
        member = Member(id=1, name="김철수", email="chulsoo@test.com")

        assert inspect(member).transient

    def test_pending_state_after_add(self, session_factory) -> None:
        member = Member(id=1, name="김철수", email="chulsoo@test.com")

        with session_factory() as session:
            session.add(member)

            assert inspect(member).pending

    def test_persistent_state_after_flush(self, session_factory) -> None:
        member = Member(id=1, name="김철수", email="chulsoo@test.com")

        with session_factory() as session:
            session.add(member)
            session.flush()

            assert inspect(member).persistent

    def test_detached_state_after_close(self, session_factory) -> None:
        with session_factory() as session:
            session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))
            session.commit()
            member = session.get(Member, 1)

        assert inspect(member).detached


class TestFlush:
    def test_autoflush_makes_pending_object_visible_to_query(self, session_factory) -> None:
        with session_factory() as session:
            session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))

            count = session.query(Member).count()

            assert count == 1


class TestMerge:
    def test_merge_detached_object_updates_persistent_row(self, session_factory) -> None:
        with session_factory() as session:
            session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))
            session.commit()
            member = session.get(Member, 1)

        member.name = "수정된이름"

        with session_factory() as new_session:
            merged = new_session.merge(member)
            new_session.commit()

            assert merged is not member
            assert new_session.get(Member, 1).name == "수정된이름"
