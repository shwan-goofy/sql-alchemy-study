"""회원 서비스."""

from ch11.domain.member import Member
from ch11.repository.member_repository import MemberRepository
from ch11.repository.team_repository import TeamRepository
from ch11.service.errors import ConflictError, NotFoundError


class DuplicateNameError(ConflictError):
    """중복 이름 예외."""


class MemberNotFoundError(NotFoundError):
    """회원 미존재 예외."""


class TeamNotFoundError(NotFoundError):
    """팀 미존재 예외."""


class MemberService:
    """회원 서비스."""

    def __init__(self, repository: MemberRepository, team_repository: TeamRepository) -> None:
        self._repository = repository
        self._team_repository = team_repository

    def join(self, name: str, team_id: int | None) -> Member:
        """회원 가입을 처리한다.

        Raises:
            DuplicateNameError: 동일 이름의 회원이 이미 존재할 때.
            TeamNotFoundError: team_id가 주어졌는데 해당 팀이 존재하지 않을 때.
        """
        if self._repository.find_by_name(name) is not None:
            raise DuplicateNameError(f"이미 존재하는 회원 이름이다: {name}")
        if team_id is not None and self._team_repository.find_by_id(team_id) is None:
            raise TeamNotFoundError(f"팀을 찾을 수 없다: {team_id}")
        return self._repository.save(Member(name=name, team_id=team_id))

    def find_member(self, member_id: int) -> Member:
        """ID로 회원을 조회한다.

        Raises:
            MemberNotFoundError: 해당 ID의 회원이 존재하지 않을 때.
        """
        member = self._repository.find_by_id(member_id)
        if member is None:
            raise MemberNotFoundError(f"회원을 찾을 수 없다: {member_id}")
        return member

    def find_all_members(self, skip: int = 0, limit: int | None = None) -> list[Member]:
        """회원을 페이징하여 조회한다.

        Args:
            skip: 건너뛸 회원 수.
            limit: 최대로 반환할 회원 수. None이면 제한하지 않는다.
        """
        return self._repository.find_all(skip=skip, limit=limit)
