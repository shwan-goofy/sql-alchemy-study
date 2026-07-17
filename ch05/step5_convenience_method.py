"""5.5 연관관계 편의 메소드: 관계 변경 지점을 한 곳으로 모은다."""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Team(Base):
    __tablename__ = "team"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    members: Mapped[list["Member"]] = relationship(back_populates="team")


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    team_id: Mapped[int | None] = mapped_column(ForeignKey("team.id"), nullable=True)

    team: Mapped["Team | None"] = relationship(back_populates="members")

    def change_team(self, team: "Team") -> None:
        """소속 팀을 변경하며 양쪽 컬렉션/참조를 항상 일관되게 유지한다."""
        if self.team is not None:
            self.team.members.remove(self)
        self.team = team
        team.members.append(self)


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        dev_team = Team(name="개발팀")
        design_team = Team(name="디자인팀")
        member = Member(name="김철수")

        member.change_team(dev_team)
        print("개발팀 소속 여부:", member in dev_team.members)

        member.change_team(design_team)
        print("변경 후 개발팀 소속 여부:", member in dev_team.members)
        print("변경 후 디자인팀 소속 여부:", member in design_team.members)

        session.add_all([dev_team, design_team, member])
        session.commit()


if __name__ == "__main__":
    run_demo()
