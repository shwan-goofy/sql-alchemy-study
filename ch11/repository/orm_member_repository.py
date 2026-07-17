"""SQLAlchemy ORM 회원 저장소 구현체."""

from sqlalchemy import ForeignKey, String, select
from sqlalchemy.orm import Mapped, Session, mapped_column

from ch11.database.connection import Base
from ch11.domain.member import Member
from ch11.repository.member_repository import MemberRepository


class MemberEntity(Base):
    """SQLAlchemy ORM 회원 엔티티. DB의 member 테이블과 매핑된다."""

    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    team_id: Mapped[int | None] = mapped_column(ForeignKey("team.id"), nullable=True)

    def to_domain(self) -> Member:
        """ORM 엔티티를 도메인 모델로 변환한다."""
        return Member(id=self.id, name=self.name, team_id=self.team_id)

    @classmethod
    def from_domain(cls, member: Member) -> "MemberEntity":
        """도메인 모델을 ORM 엔티티로 변환한다."""
        return cls(name=member.name, team_id=member.team_id)


class OrmMemberRepository(MemberRepository):
    """SQLAlchemy ORM 회원 저장소."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def save(self, member: Member) -> Member:
        entity = MemberEntity.from_domain(member)
        self._session.add(entity)
        self._session.commit()
        self._session.refresh(entity)
        return entity.to_domain()

    def find_by_id(self, member_id: int) -> Member | None:
        entity = self._session.get(MemberEntity, member_id)
        return entity.to_domain() if entity else None

    def find_by_name(self, name: str) -> Member | None:
        entity = self._session.scalars(
            select(MemberEntity).where(MemberEntity.name == name)
        ).first()
        return entity.to_domain() if entity else None

    def find_all(self, skip: int = 0, limit: int | None = None) -> list[Member]:
        stmt = select(MemberEntity).order_by(MemberEntity.id).offset(skip)
        if limit is not None:
            stmt = stmt.limit(limit)
        entities = self._session.scalars(stmt).all()
        return [e.to_domain() for e in entities]
