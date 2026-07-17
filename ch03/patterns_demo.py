"""자주 쓰는 Session 패턴: session.begin() 컨텍스트 매니저, add_all()/expire_all()."""

from ch03.database import build_engine, build_session_factory
from ch03.models import Base, Member


def run_transactional_block_demo() -> None:
    engine = build_engine(echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = build_session_factory(engine)

    # 성공 케이스: with 블록이 예외 없이 끝나면 session.begin()이 자동으로 commit 한다.
    with SessionLocal() as session, session.begin():
        session.add(Member(id=1, name="김철수", email="chulsoo@test.com"))

    with SessionLocal() as session:
        print("성공 케이스, 커밋된 회원:", session.get(Member, 1))

    # 실패 케이스: with 블록 안에서 예외가 발생하면 session.begin()이 자동으로 rollback 한다.
    try:
        with SessionLocal() as session, session.begin():
            session.add(Member(id=2, name="이영희", email="chulsoo@test.com"))  # unique 위반
    except Exception as exc:
        print("실패 케이스, 예외 발생 후 자동 rollback:", type(exc).__name__)

    with SessionLocal() as session:
        print("id=2 회원은 저장되지 않았다:", session.get(Member, 2))


def run_bulk_add_and_expire_demo() -> None:
    engine = build_engine(echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = build_session_factory(engine)

    with SessionLocal() as session:
        session.add_all(
            [
                Member(id=10, name="박민수", email="minsoo@test.com"),
                Member(id=11, name="최지우", email="jiwoo@test.com"),
                Member(id=12, name="정하늘", email="haneul@test.com"),
            ]
        )
        session.commit()

        members = session.query(Member).filter(Member.id.in_([10, 11, 12])).all()
        print("한 번에 등록한 회원 수:", len(members))

        # DB에서 이름을 직접 바꿔서, Session의 Identity Map이 들고 있는 캐시가
        # 낡은(stale) 상태가 되는 상황을 재현한다.
        session.execute(
            Member.__table__.update().where(Member.id == 10).values(name="DB에서_직접수정")
        )

        member_10 = session.get(Member, 10)
        print("expire_all() 전, 캐시에 남아있는 이름:", member_10.name)

        session.expire_all()
        member_10 = session.get(Member, 10)
        print("expire_all() 후, 다시 조회한 이름:", member_10.name)


def run_demo() -> None:
    run_transactional_block_demo()
    run_bulk_add_and_expire_demo()


if __name__ == "__main__":
    run_demo()
