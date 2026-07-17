"""3.2 Identity Map: 같은 Session + 같은 PK → 같은 객체."""

from ch03.database import build_engine, build_session_factory
from ch03.models import Base, Member


def run_demo() -> None:
    engine = build_engine()
    Base.metadata.create_all(engine)
    SessionLocal = build_session_factory(engine)

    with SessionLocal() as session:
        session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))
        session.commit()

        member1 = session.get(Member, 1)
        member2 = session.get(Member, 1)
        print("member1 is member2 ?", member1 is member2)

    with SessionLocal() as other_session:
        member3 = other_session.get(Member, 1)
        print("다른 Session의 객체와 동일한가 ?", member1 is member3)


if __name__ == "__main__":
    run_demo()
