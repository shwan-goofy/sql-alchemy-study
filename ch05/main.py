"""5장 전체 데모를 순서대로 실행하는 엔트리 포인트.

`uv run python -m ch05.main`으로 이 장의 데모 6개
(step1_fk_only, step2_relationship, step3_back_populates, step4_ownership,
step5_convenience_method, patterns_demo)를 개념이 쌓이는 순서
(FK만 사용 -> relationship() -> back_populates -> 연관관계의 주인 -> 편의 메소드 -> 자주 쓰는 패턴)
그대로 한 번에 실행한다. 각 파일은 여전히
`uv run python -m ch05.<모듈명>`으로 개별 실행할 수 있다.
"""

from ch05 import (
    patterns_demo,
    step1_fk_only,
    step2_relationship,
    step3_back_populates,
    step4_ownership,
    step5_convenience_method,
)

DEMOS = (
    ("5.1 relationship() 없이 FK 컬럼만 매핑", step1_fk_only),
    ("5.2 relationship() 사용", step2_relationship),
    ("5.3 back_populates (양방향)", step3_back_populates),
    ("5.4 연관관계의 주인 개념", step4_ownership),
    ("5.5 연관관계 편의 메소드 작성", step5_convenience_method),
    ("자주 쓰는 패턴 (order_by, @property)", patterns_demo),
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
