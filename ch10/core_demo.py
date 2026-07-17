"""10.1 SQLAlchemy Core: Table 객체만으로 CRUD."""

from sqlalchemy import create_engine, delete, insert, select, update

from ch10.models import Base, Member, Team

member_table = Member.__table__
team_table = Team.__table__


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)

    with engine.begin() as conn:
        team_id = conn.execute(insert(team_table).values(name="개발팀")).inserted_primary_key[0]
        conn.execute(insert(member_table).values(name="김철수", age=20, team_id=team_id))

        row = conn.execute(select(member_table).where(member_table.c.name == "김철수")).one()
        print("Core로 조회한 row:", row)

        conn.execute(update(member_table).where(member_table.c.name == "김철수").values(age=21))
        updated = conn.execute(select(member_table.c.age).where(member_table.c.name == "김철수")).scalar_one()
        print("Core로 UPDATE 후 age:", updated)

        conn.execute(delete(member_table).where(member_table.c.name == "김철수"))
        remaining = conn.execute(select(member_table)).all()
        print("Core로 DELETE 후 남은 row 수:", len(remaining))


if __name__ == "__main__":
    run_demo()
