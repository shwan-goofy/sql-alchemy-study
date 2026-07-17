"""팀 서비스."""

from ch11.domain.team import Team
from ch11.repository.team_repository import TeamRepository
from ch11.service.errors import NotFoundError


class TeamNotFoundError(NotFoundError):
    """팀 미존재 예외."""


class TeamService:
    """팀 서비스."""

    def __init__(self, repository: TeamRepository) -> None:
        self._repository = repository

    def create_team(self, name: str) -> Team:
        """새 팀을 생성한다."""
        return self._repository.save(Team(name=name))

    def find_team(self, team_id: int) -> Team:
        """ID로 팀을 조회한다.

        Raises:
            TeamNotFoundError: 해당 ID의 팀이 존재하지 않을 때.
        """
        team = self._repository.find_by_id(team_id)
        if team is None:
            raise TeamNotFoundError(f"팀을 찾을 수 없다: {team_id}")
        return team

    def find_all_teams(self, skip: int = 0, limit: int | None = None) -> list[Team]:
        """팀을 페이징하여 조회한다.

        Args:
            skip: 건너뛸 팀 수.
            limit: 최대로 반환할 팀 수. None이면 제한하지 않는다.
        """
        return self._repository.find_all(skip=skip, limit=limit)
