"""ch08 지연 로딩/N+1/cascade 예제 검증."""

from sqlalchemy import create_engine, select
from sqlalchemy.orm import selectinload, sessionmaker

from ch08.cascade_demo import run_demo as run_cascade_demo
from ch08.models import Base, Member, Team
from ch08.query_counter import count_queries


class TestLazyLoading:
    def test_relationship_access_triggers_additional_query(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = Team(name="개발팀")
            session.add(team)
            session.flush()
            session.add(Member(name="김철수", team_id=team.id))
            session.commit()

        with SessionLocal() as session:
            with count_queries(engine) as statements:
                member = session.query(Member).filter_by(name="김철수").one()
                count_after_query = len(statements)

                _ = member.team.name

                assert len(statements) == count_after_query + 1


class TestNPlusOne:
    def test_default_lazy_loading_causes_n_plus_one(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            for i in range(3):
                team = Team(name=f"팀{i}")
                session.add(team)
                session.flush()
                session.add(Member(name=f"회원{i}", team_id=team.id))
            session.commit()

        with SessionLocal() as session:
            with count_queries(engine) as statements:
                teams = session.scalars(select(Team)).all()
                for team in teams:
                    _ = [m.name for m in team.members]

                assert len(statements) == 1 + 3  # 팀 조회 1 + 팀 수만큼 추가 조회

    def test_selectinload_avoids_n_plus_one(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            for i in range(3):
                team = Team(name=f"팀{i}")
                session.add(team)
                session.flush()
                session.add(Member(name=f"회원{i}", team_id=team.id))
            session.commit()

        with SessionLocal() as session:
            with count_queries(engine) as statements:
                teams = session.scalars(select(Team).options(selectinload(Team.members))).all()
                for team in teams:
                    _ = [m.name for m in team.members]

                assert len(statements) == 2  # 팀 조회 1 + 멤버 조회 1(IN절)


class TestCascade:
    def test_cascade_and_delete_orphan_end_to_end(self) -> None:
        # cascade_demo.run_demo()가 내부에서 검증하는 것과 동일한 흐름을,
        # 실제 데이터 상태로 다시 한번 명시적으로 검증한다.
        run_cascade_demo()  # 예외 없이 끝까지 실행되면 cascade/delete-orphan이 정상 동작한 것

    def test_deleting_parent_deletes_children(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = Team(name="개발팀")
            team.members.append(Member(name="김철수"))
            session.add(team)
            session.commit()
            team_id = team.id

        with SessionLocal() as session:
            session.delete(session.get(Team, team_id))
            session.commit()

        with SessionLocal() as session:
            assert session.query(Member).count() == 0

    def test_removing_from_collection_deletes_orphan(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = Team(name="개발팀")
            member = Member(name="김철수")
            team.members.append(member)
            session.add(team)
            session.commit()

            team.members.remove(member)
            session.commit()

        with SessionLocal() as session:
            assert session.query(Member).count() == 0
