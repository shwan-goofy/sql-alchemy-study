"""2.4 Declarative Base로 매핑 시작."""

from sqlalchemy import String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """이 챕터의 모든 매핑 클래스가 상속하는 공통 베이스."""


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(100), unique=True)

    def __repr__(self) -> str:
        return f"Member(id={self.id!r}, name={self.name!r}, email={self.email!r})"
