"""10.5, 10.6 집계/정렬, 조인(join/outerjoin)."""

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from ch10.models import Base, Member, Team
from ch10.seed import seed


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        seed(session)

        # 10.5 팀별 인원수, 평균 나이
        stmt = (
            select(Team.name, func.count(Member.id), func.avg(Member.age))
            .join(Member, Member.team_id == Team.id)
            .group_by(Team.id)
            .order_by(Team.name)
        )
        for team_name, member_count, avg_age in session.execute(stmt):
            print(f"{team_name}: 인원수={member_count}, 평균나이={avg_age:.1f}")

        # 10.6 INNER JOIN: 회원과 팀 이름
        stmt = select(Member.name, Team.name).join(Team, Member.team_id == Team.id)
        print("INNER JOIN:", session.execute(stmt).all())

        # 10.6 OUTER JOIN: 회원이 없는 팀도 함께 나온다
        empty_team = Team(name="기획팀")  # 회원이 아직 없는 팀
        session.add(empty_team)
        session.commit()

        stmt = select(Team.name, Member.name).outerjoin(Member, Member.team_id == Team.id)
        for team_name, member_name in session.execute(stmt):
            print("OUTER JOIN row:", team_name, member_name)


if __name__ == "__main__":
    run_demo()
