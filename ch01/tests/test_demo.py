"""ch01 예제 코드가 실제로 정상 동작하는지 검증한다."""

import sqlite3

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch01 import raw_sqlite_demo
from ch01.orm_demo import Base, Member


class TestRawSqliteDemo:
    def setup_method(self) -> None:
        self.conn = sqlite3.connect(":memory:")
        raw_sqlite_demo.create_schema(self.conn)

    def teardown_method(self) -> None:
        self.conn.close()

    def test_insert_and_find(self) -> None:
        raw_sqlite_demo.insert_member(self.conn, 1, "김철수", 20)

        member = raw_sqlite_demo.find_member(self.conn, 1)

        assert member == {"member_id": 1, "name": "김철수", "age": 20}

    def test_update(self) -> None:
        raw_sqlite_demo.insert_member(self.conn, 1, "김철수", 20)

        raw_sqlite_demo.update_member(self.conn, 1, "김철수", 21)

        assert raw_sqlite_demo.find_member(self.conn, 1)["age"] == 21

    def test_delete(self) -> None:
        raw_sqlite_demo.insert_member(self.conn, 1, "김철수", 20)

        raw_sqlite_demo.delete_member(self.conn, 1)

        assert raw_sqlite_demo.find_member(self.conn, 1) is None


class TestOrmDemo:
    def setup_method(self) -> None:
        self.engine = create_engine("sqlite://")
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine)

    def teardown_method(self) -> None:
        Base.metadata.drop_all(self.engine)

    def test_insert_and_get(self) -> None:
        with self.SessionLocal() as session:
            session.add(Member(member_id=1, name="김철수", age=20))
            session.commit()

            member = session.get(Member, 1)

            assert member.name == "김철수"
            assert member.age == 20

    def test_update(self) -> None:
        with self.SessionLocal() as session:
            session.add(Member(member_id=1, name="김철수", age=20))
            session.commit()

            member = session.get(Member, 1)
            member.age = 21
            session.commit()

            assert session.get(Member, 1).age == 21

    def test_delete(self) -> None:
        with self.SessionLocal() as session:
            session.add(Member(member_id=1, name="김철수", age=20))
            session.commit()

            member = session.get(Member, 1)
            session.delete(member)
            session.commit()

            assert session.get(Member, 1) is None
