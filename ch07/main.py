"""7장 전체 데모를 순서대로 실행하는 엔트리 포인트.

`uv run python -m ch07.main`으로 이 장의 데모 7개
(joined_inheritance_demo, single_table_inheritance_demo, concrete_inheritance_demo,
mixin_demo, composite_pk_demo, multi_table_demo, validates_demo)를 한 번에 실행한다.
각 파일은 여전히 `uv run python -m ch07.<모듈명>`으로 개별 실행할 수 있다.
"""

from ch07 import (
    composite_pk_demo,
    concrete_inheritance_demo,
    joined_inheritance_demo,
    mixin_demo,
    multi_table_demo,
    single_table_inheritance_demo,
    validates_demo,
)

DEMOS = (
    ("7.1 Joined Table Inheritance", joined_inheritance_demo),
    ("7.1 Single Table Inheritance", single_table_inheritance_demo),
    ("7.1 Concrete Table Inheritance", concrete_inheritance_demo),
    ("7.2 Mixin", mixin_demo),
    ("7.3 복합 기본키 (Composite PK)", composite_pk_demo),
    ("7.4 여러 테이블에 하나의 클래스 매핑", multi_table_demo),
    ("자주 쓰는 패턴 (@validates, hybrid_property)", validates_demo),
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
