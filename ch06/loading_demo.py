"""6.5 N+1 문제와 로딩 전략(lazy, joined, selectin, raise) - Team <-> Member."""

from contextlib import contextmanager

from sqlalchemy import ForeignKey, String, create_engine, event
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    joinedload,
    mapped_column,
    raiseload,
    relationship,
    selectinload,
    sessionmaker,
)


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
    team_id: Mapped[int] = mapped_column(ForeignKey("team.id"))

    team: Mapped["Team"] = relationship(back_populates="members")


@contextmanager
def count_queries(engine):
    """이 with 블록 안에서 실행된 SQL 문 개수를 stats["count"]에 담아준다."""
    stats = {"count": 0}

    def _on_execute(conn, cursor, statement, parameters, context, executemany):
        stats["count"] += 1

    event.listen(engine, "before_cursor_execute", _on_execute)
    try:
        yield stats
    finally:
        event.remove(engine, "before_cursor_execute", _on_execute)


def _seed(SessionLocal) -> None:
    with SessionLocal() as session:
        for team_name, member_names in [
            ("개발팀", ["김철수", "이영희", "박민수"]),
            ("디자인팀", ["최지훈", "정수진"]),
            ("기획팀", ["강동원"]),
        ]:
            team = Team(name=team_name)
            team.members = [Member(name=n) for n in member_names]
            session.add(team)
        session.commit()


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    _seed(SessionLocal)

    # (1) lazy loading(기본값): team.members에 접근할 때마다 별도 쿼리가 나간다 -> N+1
    with SessionLocal() as session, count_queries(engine) as stats:
        teams = session.query(Team).all()
        result = {t.name: [m.name for m in t.members] for t in teams}
    print(f"[lazy(기본값)] 쿼리 {stats['count']}번 = 팀 조회 1 + 팀마다 members 조회 {len(teams)}번")
    print(result)

    # (2) selectinload: 팀 조회 1번 + members를 team_id IN (...)으로 한 번에 조회 -> 총 2번, 팀 개수와 무관
    with SessionLocal() as session, count_queries(engine) as stats:
        teams = session.query(Team).options(selectinload(Team.members)).all()
        result = {t.name: [m.name for m in t.members] for t in teams}
    print(f"[selectinload] 쿼리 {stats['count']}번 (팀 개수가 늘어도 항상 2번)")
    print(result)

    # (3) joinedload: 팀과 members를 LEFT OUTER JOIN으로 묶어 단 1번의 쿼리로 가져온다
    with SessionLocal() as session, count_queries(engine) as stats:
        teams = session.query(Team).options(joinedload(Team.members)).all()
        result = {t.name: [m.name for m in t.members] for t in teams}
    print(f"[joinedload] 쿼리 {stats['count']}번 (JOIN 쿼리 1개)")
    print(result)

    # (4) raiseload: eager loading을 깜빡했을 때 조용히 N+1이 발생하는 대신 예외로 바로 알려준다
    with SessionLocal() as session:
        teams = session.query(Team).options(raiseload(Team.members)).all()
        try:
            _ = teams[0].members
        except Exception as exc:
            print(f"[raiseload] members에 lazy 접근 시 예외 발생: {type(exc).__name__}")


if __name__ == "__main__":
    run_demo()
