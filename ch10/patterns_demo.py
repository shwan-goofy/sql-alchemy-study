"""자주 쓰는 패턴: exists()로 존재 여부만 확인, case()로 조건부 집계."""

from sqlalchemy import case, create_engine, exists, func, select
from sqlalchemy.orm import sessionmaker

from ch10.models import Base, Member, Team
from ch10.seed import seed


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        seed(session)

        # 패턴 1: exists() - "존재하는지"만 필요할 때는 row를 통째로 가져오지 않는다.
        # 실행되는 SQL: SELECT EXISTS (SELECT 1 FROM member WHERE member.age >= 30) AS anon_1
        stmt = select(exists().where(Member.age >= 30))
        has_member_over_30 = session.scalar(stmt)
        print("나이 30 이상 회원 존재 여부:", has_member_over_30)

        stmt = select(exists().where(Member.age >= 100))
        has_member_over_100 = session.scalar(stmt)
        print("나이 100 이상 회원 존재 여부:", has_member_over_100)

        # 패턴 2: case() - if/elif를 SQL 표현식으로 옮겨 한 번의 쿼리로 조건부 집계를 한다.
        # 실행되는 SQL: SELECT count(CASE WHEN age < 25 THEN 1 END), count(CASE WHEN age >= 25 THEN 1 END) FROM member
        age_bucket = case(
            (Member.age < 25, "20대 초중반"),
            else_="25세 이상",
        )
        stmt = select(age_bucket.label("bucket"), func.count(Member.id)).group_by(age_bucket)
        for bucket, member_count in session.execute(stmt):
            print(f"{bucket}: {member_count}명")


if __name__ == "__main__":
    run_demo()
