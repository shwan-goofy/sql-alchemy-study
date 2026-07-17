"""ch11 서비스 계층 검증: 인메모리(가짜) 저장소로 SQLAlchemy 없이 비즈니스 로직만 검증한다."""

import pytest

from ch11.domain.member import Member
from ch11.domain.team import Team
from ch11.repository.member_repository import MemberRepository
from ch11.repository.team_repository import TeamRepository
from ch11.service.member_service import (
    DuplicateNameError,
    MemberService,
    TeamNotFoundError,
)


class InMemoryTeamRepository(TeamRepository):
    """Repository 패턴 덕분에 DB 없이도 서비스 로직을 테스트할 수 있음을 보여준다."""

    def __init__(self) -> None:
        self._teams: dict[int, Team] = {}
        self._next_id = 1

    def save(self, team: Team) -> Team:
        saved = team.model_copy(update={"id": self._next_id})
        self._teams[self._next_id] = saved
        self._next_id += 1
        return saved

    def find_by_id(self, team_id: int) -> Team | None:
        return self._teams.get(team_id)

    def find_all(self, skip: int = 0, limit: int | None = None) -> list[Team]:
        values = list(self._teams.values())[skip:]
        return values[:limit] if limit is not None else values


class InMemoryMemberRepository(MemberRepository):
    def __init__(self) -> None:
        self._members: dict[int, Member] = {}
        self._next_id = 1

    def save(self, member: Member) -> Member:
        saved = member.model_copy(update={"id": self._next_id})
        self._members[self._next_id] = saved
        self._next_id += 1
        return saved

    def find_by_id(self, member_id: int) -> Member | None:
        return self._members.get(member_id)

    def find_by_name(self, name: str) -> Member | None:
        return next((m for m in self._members.values() if m.name == name), None)

    def find_all(self, skip: int = 0, limit: int | None = None) -> list[Member]:
        values = list(self._members.values())[skip:]
        return values[:limit] if limit is not None else values


class TestMemberService:
    def test_join_succeeds_without_team(self) -> None:
        service = MemberService(InMemoryMemberRepository(), InMemoryTeamRepository())

        member = service.join("김철수", team_id=None)

        assert member.id is not None
        assert member.name == "김철수"

    def test_join_with_valid_team(self) -> None:
        team_repository = InMemoryTeamRepository()
        team = team_repository.save(Team(name="개발팀"))
        service = MemberService(InMemoryMemberRepository(), team_repository)

        member = service.join("김철수", team_id=team.id)

        assert member.team_id == team.id

    def test_join_with_duplicate_name_raises(self) -> None:
        service = MemberService(InMemoryMemberRepository(), InMemoryTeamRepository())
        service.join("김철수", team_id=None)

        with pytest.raises(DuplicateNameError):
            service.join("김철수", team_id=None)

    def test_join_with_nonexistent_team_raises(self) -> None:
        service = MemberService(InMemoryMemberRepository(), InMemoryTeamRepository())

        with pytest.raises(TeamNotFoundError):
            service.join("김철수", team_id=999)
