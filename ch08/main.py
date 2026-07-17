"""8장 전체 데모를 순서대로 실행하는 엔트리 포인트.

`uv run python -m ch08.main`으로 이 장의 데모 5개
(cascade_demo, lazy_loading_demo, lazy_strategies_demo, n_plus_one_demo,
raiseload_demo)를 한 번에 실행한다. 각 파일은 여전히
`uv run python -m ch08.<모듈명>`으로 개별 실행할 수 있다.
(`query_counter.py`는 데모들이 공유하는 헬퍼 모듈이라 실행 대상이 아니다.)
"""

from ch08 import (
    cascade_demo,
    lazy_loading_demo,
    lazy_strategies_demo,
    n_plus_one_demo,
    raiseload_demo,
)

DEMOS = (
    ("8.1 지연 로딩 메커니즘", lazy_loading_demo),
    ("8.2 lazy 옵션 비교", lazy_strategies_demo),
    ("8.3 N+1 문제와 해결 (selectinload)", n_plus_one_demo),
    ("8.4, 8.5 cascade와 delete-orphan", cascade_demo),
    ("자주 쓰는 패턴: lazy='raise'", raiseload_demo),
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
