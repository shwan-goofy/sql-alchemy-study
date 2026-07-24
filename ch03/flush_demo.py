"""3.5 flush: autoflush 덕분에 commit 전에도 쿼리 결과에 반영된다."""

from ch03.database import build_engine, build_session_factory
from ch03.models import Base, Member


def run_demo() -> None:
    engine = build_engine(echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = build_session_factory(engine)

    with SessionLocal() as session:
        session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))
        session.add(Member(id=2, name="이승환", email="lsh@test.com"))

        # commit()을 아직 호출하지 않았다.
        count_before_commit = session.query(Member).count()
        print("commit 전, query 직전 autoflush로 인한 count:", count_before_commit)
        session.commit()


if __name__ == "__main__":
    run_demo()
