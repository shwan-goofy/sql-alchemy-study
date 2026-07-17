"""8.2 lazy 옵션(select/joined/subquery/selectin)별 실행 SQL 비교."""

from sqlalchemy import ForeignKey, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

from ch08.query_counter import count_queries


def build_models(lazy: str):
    class Base(DeclarativeBase):
        pass

    class Team(Base):
        __tablename__ = "team"

        id: Mapped[int] = mapped_column(primary_key=True)
        name: Mapped[str] = mapped_column(String(50))

        members: Mapped[list["Member"]] = relationship(back_populates="team", lazy=lazy)

    class Member(Base):
        __tablename__ = "member"

        id: Mapped[int] = mapped_column(primary_key=True)
        name: Mapped[str] = mapped_column(String(50))
        team_id: Mapped[int] = mapped_column(ForeignKey("team.id"))

        team: Mapped["Team"] = relationship(back_populates="members")

    return Base, Team, Member


def run_one_strategy(lazy: str) -> None:
    Base, Team, Member = build_models(lazy)
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        team = Team(name="개발팀")
        session.add(team)
        session.flush()
        session.add_all([Member(name=f"회원{i}", team_id=team.id) for i in range(3)])
        session.commit()

    with SessionLocal() as session:
        with count_queries(engine) as statements:
            # joined 전략은 컬렉션을 JOIN으로 가져오므로 중복 제거를 위해 unique()가 필요하다.
            team = session.scalars(select(Team)).unique().one()
            print(f"[lazy={lazy!r}] Team 조회 직후 SQL 수: {len(statements)}")

            member_names = [m.name for m in team.members]
            print(f"[lazy={lazy!r}] team.members 접근 후 SQL 수: {len(statements)}, 회원: {member_names}")


def run_demo() -> None:
    for lazy in ("select", "joined", "subquery", "selectin"):
        run_one_strategy(lazy)
        print()


if __name__ == "__main__":
    run_demo()
