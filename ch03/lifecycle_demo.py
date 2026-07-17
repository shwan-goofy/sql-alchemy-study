"""3.3 객체 생명주기: transient → pending → persistent → detached/deleted."""

from sqlalchemy import inspect

from ch03.database import build_engine, build_session_factory
from ch03.models import Base, Member


def describe(label: str, member: Member) -> None:
    state = inspect(member)
    print(
        f"[{label}] transient={state.transient} pending={state.pending} "
        f"persistent={state.persistent} detached={state.detached} deleted={state.deleted}"
    )


def run_demo() -> None:
    engine = build_engine(echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = build_session_factory(engine)

    member = Member(id=1, name="김철수", email="chulsoo@test.com")
    describe("생성 직후", member)

    with SessionLocal() as session:
        session.add(member)
        describe("add() 직후 (flush 전)", member)

        session.flush()
        describe("flush() 직후", member)

        session.commit()
        describe("commit() 직후", member)

        session.delete(member)
        session.flush()
        describe("delete() + flush() 직후 (commit 전)", member)

        session.rollback()  # 삭제를 취소해서 데이터는 남겨둔다 (데모 목적)

    describe("session.close() 이후", member)


if __name__ == "__main__":
    run_demo()
