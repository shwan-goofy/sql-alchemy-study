"""1장 정리: 조회 조건이 늘어날 때 raw SQL과 ORM이 어떻게 다르게 대응하는지 비교한다.

raw SQL 방식은 조건 조합(이름만 / 나이만 / 이름+나이...)마다 함수(또는 SQL)를
새로 만들어야 한다. 조건이 3개, 4개로 늘어나면 조합의 수가 기하급수적으로 늘어난다.

ORM은 쿼리 객체를 만들어두고, 필요한 조건만 `.where()`로 이어붙이면 된다.
조건이 없으면 이어붙이지 않으면 그만이라 조합별로 함수를 새로 만들 필요가 없다.
"""

import sqlite3

from sqlalchemy import Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


# ---------------------------------------------------------------------------
# 1) raw SQL 방식: 조건 조합마다 함수(또는 SQL)를 새로 만들어야 한다
# ---------------------------------------------------------------------------

def create_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE member (
            member_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            age INTEGER
        )
        """
    )
    conn.commit()


def find_members_by_name(conn: sqlite3.Connection, name: str) -> list[dict]:
    cursor = conn.execute(
        "SELECT member_id, name, age FROM member WHERE name = ?", (name,)
    )
    return [{"member_id": r[0], "name": r[1], "age": r[2]} for r in cursor.fetchall()]


def find_members_by_min_age(conn: sqlite3.Connection, min_age: int) -> list[dict]:
    cursor = conn.execute(
        "SELECT member_id, name, age FROM member WHERE age >= ?", (min_age,)
    )
    return [{"member_id": r[0], "name": r[1], "age": r[2]} for r in cursor.fetchall()]


def find_members_by_name_and_min_age(
    conn: sqlite3.Connection, name: str, min_age: int
) -> list[dict]:
    # 이름 조건, 나이 조건에 이어서 "이름+나이" 조합까지 함수가 하나 더 필요해졌다.
    # 조건이 3개, 4개로 늘어나면 이런 조합용 함수(또는 SQL)가 기하급수적으로 늘어난다.
    cursor = conn.execute(
        "SELECT member_id, name, age FROM member WHERE name = ? AND age >= ?",
        (name, min_age),
    )
    return [{"member_id": r[0], "name": r[1], "age": r[2]} for r in cursor.fetchall()]


# ---------------------------------------------------------------------------
# 2) ORM 방식: 쿼리에 조건을 필요한 만큼만 이어붙인다
# ---------------------------------------------------------------------------

class Base(DeclarativeBase):
    pass


class Member(Base):
    __tablename__ = "member"

    member_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    age: Mapped[int] = mapped_column(Integer)

    def __repr__(self) -> str:
        return f"Member(member_id={self.member_id!r}, name={self.name!r}, age={self.age!r})"


def search_members(
    session: Session, name: str | None = None, min_age: int | None = None
) -> list[Member]:
    """조건이 주어질 때만 .where()를 이어붙인다.

    name과 min_age의 조합(4가지: 둘 다 없음/이름만/나이만/둘 다)마다
    함수를 새로 만들 필요가 없다. 함수 하나로 모든 조합을 처리한다.
    """
    stmt = select(Member)
    if name is not None:
        stmt = stmt.where(Member.name == name)
    if min_age is not None:
        stmt = stmt.where(Member.age >= min_age)
    return list(session.scalars(stmt))


def run_demo() -> None:
    # --- raw SQL 방식 ---
    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    conn.execute("INSERT INTO member VALUES (1, '김철수', 20)")
    conn.execute("INSERT INTO member VALUES (2, '김철수', 30)")
    conn.execute("INSERT INTO member VALUES (3, '이영희', 25)")
    conn.commit()

    print("[raw SQL] 이름=김철수:", find_members_by_name(conn, "김철수"))
    print("[raw SQL] 나이>=25:", find_members_by_min_age(conn, 25))
    print(
        "[raw SQL] 이름=김철수 AND 나이>=25:",
        find_members_by_name_and_min_age(conn, "김철수", 25),
    )
    conn.close()

    # --- ORM 방식: 함수 하나로 모든 조합을 처리한다 ---
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(
            [
                Member(member_id=1, name="김철수", age=20),
                Member(member_id=2, name="김철수", age=30),
                Member(member_id=3, name="이영희", age=25),
            ]
        )
        session.commit()

        print("[ORM] 이름=김철수:", search_members(session, name="김철수"))
        print("[ORM] 나이>=25:", search_members(session, min_age=25))
        print(
            "[ORM] 이름=김철수 AND 나이>=25:",
            search_members(session, name="김철수", min_age=25),
        )


if __name__ == "__main__":
    run_demo()
