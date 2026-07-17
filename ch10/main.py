"""10장 전체 예제를 순서대로 실행하는 진입점.

`uv run python -m ch10.main`으로 10장의 모든 데모(core_demo ~ patterns_demo)를
한 번에 실행할 수 있다. 각 파일은 여전히 `uv run python -m ch10.<demo>`로
개별 실행도 가능하다 (`ch10/seed.py`는 다른 데모들이 공유하는 헬퍼일 뿐,
단독 실행용 데모가 아니므로 여기서 직접 실행하지 않는다).
"""

from ch10 import (
    aggregate_join_demo,
    bulk_demo,
    core_demo,
    orm_query_demo,
    patterns_demo,
    subquery_demo,
    text_sql_demo,
)

DEMOS = [
    ("10.1 Core CRUD", core_demo),
    ("10.2~10.4 ORM 2.0 스타일 쿼리 / 파라미터 바인딩 / 페이징", orm_query_demo),
    ("10.5~10.6 집계·정렬 / 조인", aggregate_join_demo),
    ("10.7 서브쿼리", subquery_demo),
    ("10.9 벌크 연산", bulk_demo),
    ("10.8 네이티브 SQL (text())", text_sql_demo),
    ("자주 쓰는 패턴 (exists, case)", patterns_demo),
]


def run_all() -> None:
    for title, module in DEMOS:
        print("=" * 70)
        print(f"[{title}] {module.__name__}")
        print("=" * 70)
        module.run_demo()
        print()


if __name__ == "__main__":
    run_all()
