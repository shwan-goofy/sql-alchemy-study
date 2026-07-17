"""ch11 저장소(Repository) 계층 검증: 실제 SQLite(인메모리)로 SQLAlchemy까지 포함해 테스트한다."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from ch11.database.connection import Base
from ch11.domain.member import Member
from ch11.domain.team import Team
from ch11.repository.orm_member_repository import OrmMemberRepository
from ch11.repository.orm_team_repository import OrmTeamRepository


@pytest.fixture
def session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    with SessionLocal() as session:
        yield session


class TestOrmTeamRepository:
    def test_save_and_find_by_id(self, session) -> None:
        repository = OrmTeamRepository(session)

        saved = repository.save(Team(name="개발팀"))

        assert saved.id is not None
        found = repository.find_by_id(saved.id)
        assert found.name == "개발팀"

    def test_find_all(self, session) -> None:
        repository = OrmTeamRepository(session)
        repository.save(Team(name="개발팀"))
        repository.save(Team(name="디자인팀"))

        teams = repository.find_all()

        assert {t.name for t in teams} == {"개발팀", "디자인팀"}


class TestOrmMemberRepository:
    def test_save_and_find_by_id(self, session) -> None:
        team = OrmTeamRepository(session).save(Team(name="개발팀"))
        repository = OrmMemberRepository(session)

        saved = repository.save(Member(name="김철수", team_id=team.id))

        assert saved.id is not None
        found = repository.find_by_id(saved.id)
        assert found.name == "김철수"
        assert found.team_id == team.id

    def test_find_by_name_returns_none_when_absent(self, session) -> None:
        repository = OrmMemberRepository(session)

        assert repository.find_by_name("없는이름") is None

    def test_find_all(self, session) -> None:
        repository = OrmMemberRepository(session)
        repository.save(Member(name="김철수", team_id=None))
        repository.save(Member(name="이영희", team_id=None))

        members = repository.find_all()

        assert {m.name for m in members} == {"김철수", "이영희"}
