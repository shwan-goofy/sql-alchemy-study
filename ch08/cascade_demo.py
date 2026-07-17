"""8.4, 8.5 cascade와 delete-orphan 동작 확인."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch08.models import Base, Member, Team


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    # cascade="all, delete-orphan" 이 걸려있는 team.members
    with SessionLocal() as session:
        team = Team(name="개발팀")
        team.members.append(Member(name="김철수"))
        team.members.append(Member(name="이영희"))
        session.add(team)
        session.commit()
        team_id = team.id

    # (1) 부모 삭제 -> cascade="delete" 덕분에 자식도 함께 삭제된다.
    with SessionLocal() as session:
        team = session.get(Team, team_id)
        session.delete(team)
        session.commit()

    with SessionLocal() as session:
        remaining_members = session.query(Member).count()
        print("팀 삭제 후 남은 회원 수 (cascade 덕분에 0이어야 함):", remaining_members)

    # (2) delete-orphan: 컬렉션에서 제거하기만 해도 자식이 삭제된다.
    with SessionLocal() as session:
        team = Team(name="디자인팀")
        member = Member(name="박영수")
        team.members.append(member)
        session.add(team)
        session.commit()

        team.members.remove(member)  # 삭제 API를 호출한 적 없다!
        session.commit()

    with SessionLocal() as session:
        remaining_members = session.query(Member).filter_by(name="박영수").count()
        print("컬렉션에서만 제거한 회원이 delete-orphan으로 삭제되었는가 (0이어야 함):", remaining_members)


if __name__ == "__main__":
    run_demo()
