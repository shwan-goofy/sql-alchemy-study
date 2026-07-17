"""5.4 연관관계의 주인: back_populates 없이 비FK 쪽만 조작했을 때의 차이.

Member.team_id가 실제 FK 컬럼(연관관계의 주인)이다.
back_populates를 연결하지 않으면, Team.members만 조작해도
flush 시점에 FK는 정확히 반영되지만 member.team은 flush 전까지 갱신되지 않는다.
"""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Team(Base):
    __tablename__ = "team"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    # back_populates 없이 독립적으로 선언 (일부러 연결하지 않음)
    members: Mapped[list["Member"]] = relationship(overlaps="team")


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    team_id: Mapped[int | None] = mapped_column(ForeignKey("team.id"), nullable=True)

    team: Mapped["Team | None"] = relationship(overlaps="members")


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        team = Team(name="개발팀")
        member = Member(name="김철수")

        team.members.append(member)  # FK가 없는 쪽(Team)만 조작
        session.add(team)

        print("flush 전 member.team_id:", member.team_id)
        print("flush 전 member.team:", member.team)

        session.flush()
        print("flush 후 member.team_id:", member.team_id)
        print("flush 후 member.team:", member.team)


if __name__ == "__main__":
    run_demo()
