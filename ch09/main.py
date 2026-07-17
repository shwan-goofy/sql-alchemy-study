"""9장 전체 데모를 순서대로 실행하는 엔트리 포인트.

`uv run python -m ch09.main`으로 이 장의 데모 3개
(composite_demo, type_decorator_demo, value_collection_demo)를
개념이 쌓이는 순서(Composite 타입 -> Enum/TypeDecorator 패턴 -> 값 타입 컬렉션)
그대로 한 번에 실행한다. 각 파일은 여전히
`uv run python -m ch09.<모듈명>`으로 개별 실행할 수 있다.
(query_counter는 데모가 아니라 공용 헬퍼 모듈이므로 여기서 직접 실행하지 않는다.)
"""

from ch09 import composite_demo, type_decorator_demo, value_collection_demo

DEMOS = (
    ("9.2~9.3 Composite 타입과 불변/값 비교", composite_demo),
    ("자주 쓰는 패턴 (Enum, TypeDecorator)", type_decorator_demo),
    ("9.4 값 타입 컬렉션 (association_proxy)", value_collection_demo),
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
