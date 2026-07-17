"""5.2 relationship()으로 Member -> Team 단방향 객체 참조 추가."""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Team(Base):
    __tablename__ = "team"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    team_id: Mapped[int] = mapped_column(ForeignKey("team.id"))

    team: Mapped["Team"] = relationship()


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        team = Team(name="개발팀")
        session.add(team)
        session.flush()
        session.add(Member(name="김철수", team_id=team.id))
        session.commit()

        member = session.query(Member).filter_by(name="김철수").one()
        print("member.team.name:", member.team.name)  # 재조회 없이 바로 접근


if __name__ == "__main__":
    run_demo()
