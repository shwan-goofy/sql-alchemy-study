"""ch10 쿼리 언어 예제 검증."""

from sqlalchemy import create_engine, func, insert, select, text, update
from sqlalchemy.orm import sessionmaker

from ch10.models import Base, Member, Team
from ch10.seed import seed


def make_session_factory():
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)


class TestCore:
    def test_core_crud_without_orm_classes(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        member_table = Member.__table__
        team_table = Team.__table__

        with engine.begin() as conn:
            team_id = conn.execute(insert(team_table).values(name="개발팀")).inserted_primary_key[0]
            conn.execute(insert(member_table).values(name="김철수", age=20, team_id=team_id))

            row = conn.execute(select(member_table).where(member_table.c.name == "김철수")).one()
            assert row.age == 20

            conn.execute(update(member_table).where(member_table.c.name == "김철수").values(age=21))
            updated_age = conn.execute(
                select(member_table.c.age).where(member_table.c.name == "김철수")
            ).scalar_one()
            assert updated_age == 21


class TestOrmQuery:
    def test_where_and_bind_parameter_safety(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            seed(session)

            members = session.scalars(select(Member).where(Member.age >= 22)).all()
            assert {m.name for m in members} == {"이영희", "박영수", "최민지"}

            malicious_name = "김철수'; DROP TABLE member; --"
            result = session.scalars(select(Member).where(Member.name == malicious_name)).all()
            assert result == []

            member_count = session.scalar(select(func.count()).select_from(Member))
            assert member_count == 4

    def test_paging_with_limit_offset(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            seed(session)

            page = session.scalars(select(Member).order_by(Member.id).limit(2).offset(1)).all()

            assert [m.name for m in page] == ["이영희", "박영수"]


class TestAggregateAndJoin:
    def test_group_by_produces_per_team_stats(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            seed(session)

            stmt = (
                select(Team.name, func.count(Member.id), func.avg(Member.age))
                .join(Member, Member.team_id == Team.id)
                .group_by(Team.id)
                .order_by(Team.name)
            )
            results = session.execute(stmt).all()

            assert results[0][0] == "개발팀"
            assert results[0][1] == 3

    def test_outerjoin_includes_teams_without_members(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            seed(session)
            session.add(Team(name="기획팀"))
            session.commit()

            stmt = select(Team.name, Member.name).outerjoin(Member, Member.team_id == Team.id)
            rows = session.execute(stmt).all()

            planning_rows = [r for r in rows if r[0] == "기획팀"]
            assert planning_rows == [("기획팀", None)]


class TestSubquery:
    def test_scalar_subquery_filters_above_average(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            seed(session)

            avg_age_subquery = select(func.avg(Member.age)).scalar_subquery()
            older_than_average = session.scalars(select(Member).where(Member.age > avg_age_subquery)).all()

            assert {m.name for m in older_than_average} == {"이영희", "박영수"}


class TestNativeSql:
    def test_text_with_bind_parameter(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            seed(session)

            stmt = text("SELECT name, age FROM member WHERE age >= :min_age ORDER BY age")
            rows = session.execute(stmt, {"min_age": 22}).all()

            assert [r[0] for r in rows] == ["최민지", "이영희", "박영수"]


class TestBulkOperations:
    def test_bulk_insert_via_dict_list(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            team = Team(name="개발팀")
            session.add(team)
            session.commit()

            session.execute(
                insert(Member),
                [
                    {"name": "회원1", "age": 20, "team_id": team.id},
                    {"name": "회원2", "age": 22, "team_id": team.id},
                ],
            )
            session.commit()

            assert session.scalar(select(func.count()).select_from(Member)) == 2

    def test_bulk_update_with_synchronize_session_false_is_stale_until_commit(self) -> None:
        SessionLocal = make_session_factory()

        with SessionLocal() as session:
            team = Team(name="개발팀")
            session.add(team)
            session.commit()
            session.add(Member(name="회원1", age=20, team_id=team.id))
            session.commit()

            member = session.scalars(select(Member).where(Member.name == "회원1")).one()

            session.execute(
                update(Member)
                .where(Member.team_id == team.id)
                .values(age=Member.age + 1)
                .execution_options(synchronize_session=False)
            )

            assert member.age == 20  # commit 전까지는 갱신되지 않음

            session.commit()

            assert member.age == 21  # commit 이후 expire_on_commit으로 재조회됨
