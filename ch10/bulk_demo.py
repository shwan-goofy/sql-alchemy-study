"""10.9 벌크 연산: bulk insert/update와 Identity Map 미반영 주의사항."""

from sqlalchemy import create_engine, insert, select, update
from sqlalchemy.orm import sessionmaker

from ch10.models import Base, Member, Team


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        team = Team(name="개발팀")
        session.add(team)
        session.commit()
        team_id = team.id

        # 벌크 INSERT: 객체를 만들지 않고 딕셔너리 리스트를 그대로 전달
        session.execute(
            insert(Member),
            [
                {"name": "회원1", "age": 20, "team_id": team_id},
                {"name": "회원2", "age": 22, "team_id": team_id},
                {"name": "회원3", "age": 24, "team_id": team_id},
            ],
        )
        session.commit()

        member = session.scalars(select(Member).where(Member.name == "회원1")).one()
        print("벌크 INSERT 전 age (메모리에 로딩됨):", member.age)

        # 벌크 UPDATE: synchronize_session=False로 실행하면 세션의 변경 감지를 거치지 않고
        # DB에 UPDATE만 실행한다 (대량 처리 시 가장 빠른 방식).
        session.execute(
            update(Member)
            .where(Member.team_id == team_id)
            .values(age=Member.age + 1)
            .execution_options(synchronize_session=False)
        )
        # commit() 전에 확인해야 한다. commit() 이후에는 기본 expire_on_commit=True 때문에
        # 어차피 다음 접근 시 자동으로 다시 조회되어 최신 값을 보게 된다.
        print("벌크 UPDATE 직후(commit 전), 이미 로딩되어 있던 객체의 age (자동 반영 안 됨):", member.age)

        session.commit()
        print("commit() 이후 (expire_on_commit으로 자동 재조회됨):", member.age)


if __name__ == "__main__":
    run_demo()
