"""1장(ORM과 문제점) 전체를 순서대로 실행하는 진입점.

`uv run python -m ch01.main` 한 번으로 이 장의 데모 3개
(raw_sqlite_demo, orm_demo, patterns_demo)를 순서대로 모두 실행한다.
각 파일은 여전히 `uv run python -m ch01.<module>` 형태로 개별 실행도 가능하다.
"""

from ch01 import orm_demo, patterns_demo, raw_sqlite_demo


def run_demo() -> None:
    print("\n=== 1.1 raw_sqlite_demo ===\n")
    raw_sqlite_demo.run_demo()

    print("\n=== 1.3 orm_demo ===\n")
    orm_demo.run_demo()

    print("\n=== 자주 쓰는 패턴: patterns_demo ===\n")
    patterns_demo.run_demo()


if __name__ == "__main__":
    run_demo()
