"""8.1 지연 로딩: member.team에 접근하는 순간에만 SQL이 실행된다."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch08.models import Base, Member, Team
from ch08.query_counter import count_queries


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

    with SessionLocal() as session:
        with count_queries(engine) as statements:
            member = session.query(Member).filter_by(name="김철수").one()
            print(f"member 조회 직후 실행된 SQL 수: {len(statements)}")

            _ = member.name  # 이미 로딩된 컬럼이라 SQL 추가 없음
            print(f"member.name 접근 후 실행된 SQL 수: {len(statements)}")

            _ = member.team.name  # 이 순간 team을 조회하는 SELECT가 실행된다
            print(f"member.team.name 접근 후 실행된 SQL 수: {len(statements)}")


if __name__ == "__main__":
    run_demo()
