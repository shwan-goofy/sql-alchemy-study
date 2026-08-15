"""6.4 cascade와 delete-orphan - Team <-> Member."""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class TeamKeepMembers(Base):
    """cascade를 지정하지 않은 기본값(save-update, merge) - 팀을 지워도 팀원은 남는다."""

    __tablename__ = "team_keep"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    members: Mapped[list["MemberKeepTeam"]] = relationship(back_populates="team")


class MemberKeepTeam(Base):
    __tablename__ = "member_keep"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    team_id: Mapped[int | None] = mapped_column(ForeignKey("team_keep.id"))

    team: Mapped["TeamKeepMembers | None"] = relationship(back_populates="members")


class TeamCascade(Base):
    """cascade="all, delete-orphan" - 팀을 지우면 팀원도 함께 삭제된다."""

    __tablename__ = "team_cascade"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    members: Mapped[list["MemberCascadeTeam"]] = relationship(
        back_populates="team", cascade="all, delete-orphan"
    )


class MemberCascadeTeam(Base):
    __tablename__ = "member_cascade"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    team_id: Mapped[int | None] = mapped_column(ForeignKey("team_cascade.id"))

    team: Mapped["TeamCascade | None"] = relationship(back_populates="members")


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    # (1) cascade 지정 없음(기본값): 팀 삭제 시 팀원은 남고 team_id만 NULL이 된다.
    with SessionLocal() as session:
        team = TeamKeepMembers(name="개발팀")
        team.members = [MemberKeepTeam(name="김철수"), MemberKeepTeam(name="이영희")]
        session.add(team)
        session.commit()

        session.delete(team)
        session.commit()

        remaining = session.query(MemberKeepTeam).all()
        print("[cascade 없음] 팀 삭제 후 남은 팀원:", [(m.name, m.team_id) for m in remaining])

    # (2) cascade="all, delete-orphan": 팀 삭제 시 팀원도 함께 삭제된다.
    with SessionLocal() as session:
        team = TeamCascade(name="디자인팀")
        team.members = [MemberCascadeTeam(name="최지훈"), MemberCascadeTeam(name="정수진")]
        session.add(team)
        session.commit()

        session.delete(team)
        session.commit()

        remaining = session.query(MemberCascadeTeam).all()
        print("[cascade=all, delete-orphan] 팀 삭제 후 남은 팀원:", remaining)

    # (3) delete-orphan: 부모를 지우지 않고 컬렉션에서 빼기만 해도 DB에서 삭제된다.
    with SessionLocal() as session:
        team = TeamCascade(name="기획팀")
        member = MemberCascadeTeam(name="강동원")
        team.members = [member]
        session.add(team)
        session.commit()

        team.members.remove(member)  # session.delete()를 호출하지 않고 컬렉션에서만 제거
        session.commit()

        print(
            "[delete-orphan] 컬렉션에서 제거된 팀원이 DB에서도 삭제됐는가:",
            session.query(MemberCascadeTeam).filter_by(name="강동원").first() is None,
        )


if __name__ == "__main__":
    run_demo()
