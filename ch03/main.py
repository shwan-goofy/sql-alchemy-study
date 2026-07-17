"""3장 전체 데모를 순서대로 실행하는 진입점.

`uv run python -m ch03.main`으로 이 장의 모든 데모(flush, identity map,
lifecycle, merge, patterns)를 한 번에 실행할 수 있다. 각 데모 파일은 이 파일과
무관하게 `uv run python -m ch03.<module>`로 개별 실행도 계속 가능하다.
"""

from ch03 import flush_demo, identity_map_demo, lifecycle_demo, merge_demo, patterns_demo

DEMOS = (
    ("3.5 flush", flush_demo),
    ("3.2 identity map", identity_map_demo),
    ("3.3 object lifecycle", lifecycle_demo),
    ("3.6 merge", merge_demo),
    ("자주 쓰는 패턴", patterns_demo),
)


def run_all() -> None:
    for title, module in DEMOS:
        print(f"\n{'=' * 60}\n{title} ({module.__name__})\n{'=' * 60}")
        module.run_demo()


if __name__ == "__main__":
    run_all()
