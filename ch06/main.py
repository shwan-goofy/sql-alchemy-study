"""6장 전체 데모를 순서대로 실행하는 엔트리 포인트.

`uv run python -m ch06.main`으로 이 장의 데모 6개
(onetoone_demo, association_table_demo, association_object_demo,
cascade_demo, loading_demo, self_referential_demo)를
문서(docs/ch06.md) 순서 그대로 한 번에 실행한다.
각 파일은 여전히 `uv run python -m ch06.<모듈명>`으로 개별 실행할 수 있다.
"""

from ch06 import (
    association_object_demo,
    association_table_demo,
    cascade_demo,
    loading_demo,
    onetoone_demo,
    self_referential_demo,
)

DEMOS = (
    ("6.2 일대일 관계 (uselist=False) - Member <-> Locker", onetoone_demo),
    ("6.3(1) 다대다: 순수 연결 테이블(secondary) - Item <-> Category", association_table_demo),
    ("6.3(2) 다대다: 연관관계 객체 - Order <-> Item (경유: OrderItem)", association_object_demo),
    ("6.4 cascade와 delete-orphan - Team <-> Member", cascade_demo),
    ("6.5 N+1 문제와 로딩 전략 - Team <-> Member", loading_demo),
    ("자주 쓰는 패턴: 자기참조 관계 - Employee 조직도", self_referential_demo),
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
