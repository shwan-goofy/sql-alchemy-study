"""ch10 자주 쓰는 패턴(exists, case) 검증."""

from sqlalchemy import case, create_engine, exists, func, select
from sqlalchemy.orm import sessionmaker

from ch10.models import Base, Member
from ch10.seed import seed


def make_session_factory():
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)


class TestExistsPattern:
    def test_exists_returns_true_when_matching_row_present(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            seed(session)

            stmt = select(exists().where(Member.age >= 30))
            assert session.scalar(stmt) is True

    def test_exists_returns_false_when_no_matching_row(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            seed(session)

            stmt = select(exists().where(Member.age >= 100))
            assert session.scalar(stmt) is False


class TestCasePattern:
    def test_case_expression_buckets_ages_in_one_query(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            seed(session)

            age_bucket = case(
                (Member.age < 25, "20대 초중반"),
                else_="25세 이상",
            )
            stmt = select(age_bucket.label("bucket"), func.count(Member.id)).group_by(age_bucket)
            results = dict(session.execute(stmt).all())

            # seed(): 김철수(20), 이영희(25), 박영수(30), 최민지(22) -> 초중반 2명, 25세 이상 2명
            assert results == {"20대 초중반": 2, "25세 이상": 2}
