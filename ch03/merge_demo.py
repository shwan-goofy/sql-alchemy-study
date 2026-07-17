"""3.6 close() 이후 detached 객체를 merge()로 다시 영속화하는 예제."""

from ch03.database import build_engine, build_session_factory
from ch03.models import Base, Member


def run_demo() -> None:
    engine = build_engine(echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = build_session_factory(engine)

    with SessionLocal() as session:
        session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))
        session.commit()
        member = session.get(Member, 1)

    # with 블록을 벗어나며 session.close()가 호출되어 member는 detached 상태다.
    member.name = "수정된이름"

    with SessionLocal() as new_session:
        merged = new_session.merge(member)
        new_session.commit()
        print("merge 후 DB에 반영된 이름:", new_session.get(Member, 1).name)
        print("merge()가 반환한 객체와 원본 detached 객체가 같은가 ?", merged is member)


if __name__ == "__main__":
    run_demo()
