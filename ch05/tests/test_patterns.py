"""ch05 자주 쓰는 패턴(order_by, 편의 property) 검증."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch05 import patterns_demo


class TestOrderByPattern:
    def test_members_are_always_loaded_in_name_order(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        patterns_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = patterns_demo.Team(name="개발팀")
            team.members.append(patterns_demo.Member(name="박영희"))
            team.members.append(patterns_demo.Member(name="김철수"))
            team.members.append(patterns_demo.Member(name="이민수"))

            session.add(team)
            session.commit()
            session.expire_all()

            team = session.query(patterns_demo.Team).filter_by(name="개발팀").one()

            assert [member.name for member in team.members] == ["김철수", "박영희", "이민수"]


class TestMemberCountProperty:
    def test_member_count_reflects_relationship_collection(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        patterns_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = patterns_demo.Team(name="개발팀")
            assert team.member_count == 0

            team.members.append(patterns_demo.Member(name="김철수"))
            team.members.append(patterns_demo.Member(name="박영희"))
            assert team.member_count == 2

            session.add(team)
            session.commit()
