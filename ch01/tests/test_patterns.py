"""ch01/patterns_demo.py의 raw SQL / ORM 조회 함수가 정상 동작하는지 검증한다."""

import sqlite3

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ch01 import patterns_demo
from ch01.patterns_demo import Base, Member, search_members


class TestRawSqlSearch:
    def setup_method(self) -> None:
        self.conn = sqlite3.connect(":memory:")
        patterns_demo.create_schema(self.conn)
        self.conn.execute("INSERT INTO member VALUES (1, '김철수', 20)")
        self.conn.execute("INSERT INTO member VALUES (2, '김철수', 30)")
        self.conn.execute("INSERT INTO member VALUES (3, '이영희', 25)")
        self.conn.commit()

    def teardown_method(self) -> None:
        self.conn.close()

    def test_find_by_name(self) -> None:
        result = patterns_demo.find_members_by_name(self.conn, "김철수")

        assert len(result) == 2

    def test_find_by_min_age(self) -> None:
        result = patterns_demo.find_members_by_min_age(self.conn, 25)

        assert {m["member_id"] for m in result} == {2, 3}

    def test_find_by_name_and_min_age(self) -> None:
        result = patterns_demo.find_members_by_name_and_min_age(self.conn, "김철수", 25)

        assert len(result) == 1
        assert result[0]["member_id"] == 2


class TestOrmSearch:
    def setup_method(self) -> None:
        self.engine = create_engine("sqlite://")
        Base.metadata.create_all(self.engine)
        self.session = Session(self.engine)
        self.session.add_all(
            [
                Member(member_id=1, name="김철수", age=20),
                Member(member_id=2, name="김철수", age=30),
                Member(member_id=3, name="이영희", age=25),
            ]
        )
        self.session.commit()

    def teardown_method(self) -> None:
        self.session.close()
        Base.metadata.drop_all(self.engine)

    def test_no_condition_returns_all(self) -> None:
        result = search_members(self.session)

        assert len(result) == 3

    def test_filter_by_name_only(self) -> None:
        result = search_members(self.session, name="김철수")

        assert {m.member_id for m in result} == {1, 2}

    def test_filter_by_min_age_only(self) -> None:
        result = search_members(self.session, min_age=25)

        assert {m.member_id for m in result} == {2, 3}

    def test_filter_by_name_and_min_age(self) -> None:
        result = search_members(self.session, name="김철수", min_age=25)

        assert len(result) == 1
        assert result[0].member_id == 2
