"""4장 전체 데모를 순서대로 실행하는 엔트리 포인트.

`uv run python -m ch04.main`으로 이 장의 데모 5개
(imperative_demo, schema_demo, pk_strategy_demo, column_types_demo, patterns_demo)를
한 번에 실행한다. 각 파일은 여전히 `uv run python -m ch04.<모듈명>`으로 개별 실행할 수 있다.
"""

from ch04 import (
    column_types_demo,
    imperative_demo,
    patterns_demo,
    pk_strategy_demo,
    schema_demo,
)

DEMOS = (
    ("4.1 Imperative 매핑", imperative_demo),
    ("4.2, 4.3 Table/Column 매핑과 create_all()", schema_demo),
    ("4.4 기본 키 전략", pk_strategy_demo),
    ("4.5 컬럼 타입 레퍼런스", column_types_demo),
    ("자주 쓰는 패턴 (default/server_default, __table_args__)", patterns_demo),
)


def run_all() -> None:
    for title, module in DEMOS:
        print("=" * 60)
        print(f"[{title}] {module.__name__}")
        print("=" * 60)
        module.run_demo()
        print()


if __name__ == "__main__":
    run_all()
