"""자주 쓰는 패턴: lazy="raise"로 실수로 발생하는 지연 로딩을 예외로 조기에 잡아낸다."""

from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, selectinload, sessionmaker


class Base(DeclarativeBase):
    pass


class Team(Base):
    __tablename__ = "team"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    # 지연 로딩을 아예 금지한다: 옵션 없이 접근하면 SQL 대신 예외가 발생한다.
    members: Mapped[list["Member"]] = relationship(back_populates="team", lazy="raise")


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    team_id: Mapped[int] = mapped_column(ForeignKey("team.id"))

    team: Mapped["Team"] = relationship(back_populates="members", lazy="raise")


def seed(SessionLocal) -> None:
    with SessionLocal() as session:
        team = Team(name="개발팀")
        session.add(team)
        session.flush()
        session.add_all([Member(name=f"회원{i}", team_id=team.id) for i in range(3)])
        session.commit()


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    seed(SessionLocal)

    # (1) 옵션 없이 접근하면 지연 로딩 대신 예외가 발생한다.
    with SessionLocal() as session:
        team = session.scalars(select(Team)).one()
        try:
            _ = team.members
        except InvalidRequestError as e:
            print(f"lazy='raise' 덕분에 실수로 지연 로딩을 막았다: {type(e).__name__}")

    # (2) selectinload로 미리 로딩을 명시하면 예외 없이 정상 동작한다.
    with SessionLocal() as session:
        team = session.scalars(select(Team).options(selectinload(Team.members))).one()
        member_names = [m.name for m in team.members]
        print(f"selectinload로 미리 로딩했으므로 예외 없이 접근: {member_names}")


if __name__ == "__main__":
    run_demo()
