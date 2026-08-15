"""ch06 N+1 / 로딩 전략(lazy, joined, selectin, raise) 예제 검증."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import joinedload, raiseload, selectinload, sessionmaker

from ch06 import loading_demo
from ch06.loading_demo import count_queries


@pytest.fixture
def session_factory():
    engine = create_engine("sqlite://", echo=False)
    loading_demo.Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    loading_demo._seed(SessionLocal)
    return engine, SessionLocal


class TestLoadingStrategies:
    def test_lazy_loading_causes_n_plus_one_queries(self, session_factory) -> None:
        engine, SessionLocal = session_factory

        with SessionLocal() as session, count_queries(engine) as stats:
            teams = session.query(loading_demo.Team).all()
            for team in teams:
                _ = [m.name for m in team.members]

        assert stats["count"] == 1 + len(teams)

    def test_selectinload_uses_constant_two_queries(self, session_factory) -> None:
        engine, SessionLocal = session_factory

        with SessionLocal() as session, count_queries(engine) as stats:
            teams = session.query(loading_demo.Team).options(selectinload(loading_demo.Team.members)).all()
            for team in teams:
                _ = [m.name for m in team.members]

        assert stats["count"] == 2

    def test_joinedload_uses_a_single_query(self, session_factory) -> None:
        engine, SessionLocal = session_factory

        with SessionLocal() as session, count_queries(engine) as stats:
            teams = session.query(loading_demo.Team).options(joinedload(loading_demo.Team.members)).all()
            for team in teams:
                _ = [m.name for m in team.members]

        assert stats["count"] == 1

    def test_raiseload_raises_instead_of_lazy_loading(self, session_factory) -> None:
        _, SessionLocal = session_factory

        with SessionLocal() as session:
            teams = session.query(loading_demo.Team).options(raiseload(loading_demo.Team.members)).all()
            with pytest.raises(Exception):
                _ = teams[0].members
