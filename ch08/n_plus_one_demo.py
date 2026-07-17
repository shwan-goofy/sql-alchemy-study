"""8.3 N+1 문제와 selectinload를 이용한 해결."""

from sqlalchemy import create_engine, select
from sqlalchemy.orm import selectinload, sessionmaker

from ch08.models import Base, Member, Team
from ch08.query_counter import count_queries

TEAM_COUNT = 5


def seed(SessionLocal) -> None:
    with SessionLocal() as session:
        for i in range(TEAM_COUNT):
            team = Team(name=f"팀{i}")
            session.add(team)
            session.flush()
            session.add(Member(name=f"회원{i}", team_id=team.id))
        session.commit()


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    seed(SessionLocal)

    with SessionLocal() as session:
        with count_queries(engine) as statements:
            teams = session.scalars(select(Team)).all()
            for team in teams:
                _ = [m.name for m in team.members]  # 팀마다 지연 로딩 SQL 발생

        print(f"N+1 발생: 팀 {TEAM_COUNT}개 조회에 총 {len(statements)}번의 SQL 실행")

    with SessionLocal() as session:
        with count_queries(engine) as statements:
            teams = session.scalars(select(Team).options(selectinload(Team.members))).all()
            for team in teams:
                _ = [m.name for m in team.members]  # 이미 로딩되어 추가 SQL 없음

        print(f"selectinload 적용: 팀 {TEAM_COUNT}개 조회에 총 {len(statements)}번의 SQL 실행")


if __name__ == "__main__":
    run_demo()
