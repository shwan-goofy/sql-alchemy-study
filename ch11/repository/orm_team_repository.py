"""SQLAlchemy ORM 팀 저장소 구현체."""

from sqlalchemy import String, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from ch11.database.connection import Base
from ch11.domain.team import Team
from ch11.repository.team_repository import TeamRepository


class TeamEntity(Base):
    """SQLAlchemy ORM 팀 엔티티. DB의 team 테이블과 매핑된다."""

    __tablename__ = "team"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    def to_domain(self) -> Team:
        """ORM 엔티티를 도메인 모델로 변환한다."""
        return Team(id=self.id, name=self.name)

    @classmethod
    def from_domain(cls, team: Team) -> "TeamEntity":
        """도메인 모델을 ORM 엔티티로 변환한다."""
        return cls(name=team.name)


class OrmTeamRepository(TeamRepository):
    """SQLAlchemy ORM 팀 저장소."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, team: Team) -> Team:
        entity = TeamEntity.from_domain(team)
        self._session.add(entity)
        self._session.commit()
        self._session.refresh(entity)
        return entity.to_domain()

    def find_by_id(self, team_id: int) -> Team | None:
        entity = self._session.get(TeamEntity, team_id)
        return entity.to_domain() if entity else None

    def find_all(self, skip: int = 0, limit: int | None = None) -> list[Team]:
        stmt = select(TeamEntity).order_by(TeamEntity.id).offset(skip)
        if limit is not None:
            stmt = stmt.limit(limit)
        entities = self._session.scalars(stmt).all()
        return [e.to_domain() for e in entities]
