"""10.7 서브쿼리: 평균 나이보다 많은 회원 조회."""

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from ch10.models import Base, Member
from ch10.seed import seed


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        seed(session)

        avg_age_subquery = select(func.avg(Member.age)).scalar_subquery()

        stmt = select(Member).where(Member.age > avg_age_subquery)
        older_than_average = session.scalars(stmt).all()

        avg_age = session.scalar(select(func.avg(Member.age)))
        print("전체 평균 나이:", avg_age)
        print("평균보다 나이 많은 회원:", [(m.name, m.age) for m in older_than_average])


if __name__ == "__main__":
    run_demo()
