"""1.1 SQL 반복 문제를 보여주는 raw sqlite3 예제.

Member를 등록/조회/수정/삭제하는 데 필요한 SQL을 전부 손으로 작성한다.
필드가 바뀌면 아래 함수들을 전부 찾아 고쳐야 한다는 점,
row와 파이썬 객체(dict) 사이의 변환을 매번 직접 해야 한다는 점에 주목하자.
"""

import sqlite3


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


def insert_member(conn: sqlite3.Connection, member_id: int, name: str, age: int) -> None:
    conn.execute(
        "INSERT INTO member(member_id, name, age) VALUES (?, ?, ?)",
        (member_id, name, age),
    )
    conn.commit()


def find_member(conn: sqlite3.Connection, member_id: int) -> dict | None:
    cursor = conn.execute(
        "SELECT member_id, name, age FROM member WHERE member_id = ?",
        (member_id,),
    )
    row = cursor.fetchone()
    if row is None:
        return None
    return {"member_id": row[0], "name": row[1], "age": row[2]}


def update_member(conn: sqlite3.Connection, member_id: int, name: str, age: int) -> None:
    conn.execute(
        "UPDATE member SET name = ?, age = ? WHERE member_id = ?",
        (name, age, member_id),
    )
    conn.commit()


def delete_member(conn: sqlite3.Connection, member_id: int) -> None:
    conn.execute("DELETE FROM member WHERE member_id = ?", (member_id,))
    conn.commit()


def run_demo() -> None:
    conn = sqlite3.connect(":memory:")
    create_schema(conn)

    insert_member(conn, 1, "김철수", 20)
    print("등록 직후:", find_member(conn, 1))

    update_member(conn, 1, "김철수", 21)
    print("수정 직후:", find_member(conn, 1))

    delete_member(conn, 1)
    print("삭제 직후:", find_member(conn, 1))

    conn.close()


if __name__ == "__main__":
    run_demo()
