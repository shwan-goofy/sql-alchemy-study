"""ch08 자주 쓰는 패턴(lazy="raise") 검증."""

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.orm import selectinload, sessionmaker

from ch08.raiseload_demo import Base, Team, seed


class TestRaiseload:
    def test_accessing_unloaded_relationship_raises(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        seed(SessionLocal)

        with SessionLocal() as session:
            team = session.scalars(select(Team)).one()
            with pytest.raises(InvalidRequestError):
                _ = team.members

    def test_selectinload_avoids_raise(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)
        seed(SessionLocal)

        with SessionLocal() as session:
            team = session.scalars(select(Team).options(selectinload(Team.members))).one()
            assert [m.name for m in team.members] == ["회원0", "회원1", "회원2"]
