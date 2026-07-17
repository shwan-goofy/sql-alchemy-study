"""ch10 예제 공통 시드 데이터."""

from sqlalchemy.orm import Session

from ch10.models import Member, Team


def seed(session: Session) -> None:
    dev_team = Team(name="개발팀")
    design_team = Team(name="디자인팀")
    session.add_all([dev_team, design_team])
    session.flush()

    session.add_all(
        [
            Member(name="김철수", age=20, team_id=dev_team.id),
            Member(name="이영희", age=25, team_id=dev_team.id),
            Member(name="박영수", age=30, team_id=dev_team.id),
            Member(name="최민지", age=22, team_id=design_team.id),
        ]
    )
    session.commit()
