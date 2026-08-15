"""ch06 cascade/delete-orphan 예제 검증."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch06 import cascade_demo


class TestCascade:
    def test_without_cascade_deleting_parent_leaves_orphan_rows(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        cascade_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = cascade_demo.TeamKeepMembers(name="개발팀")
            team.members = [cascade_demo.MemberKeepTeam(name="김철수")]
            session.add(team)
            session.commit()

            session.delete(team)
            session.commit()

            remaining = session.query(cascade_demo.MemberKeepTeam).all()
            assert len(remaining) == 1
            assert remaining[0].team_id is None

    def test_cascade_delete_orphan_removes_children_when_parent_deleted(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        cascade_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = cascade_demo.TeamCascade(name="디자인팀")
            team.members = [cascade_demo.MemberCascadeTeam(name="최지훈")]
            session.add(team)
            session.commit()

            session.delete(team)
            session.commit()

            assert session.query(cascade_demo.MemberCascadeTeam).count() == 0

    def test_cascade_delete_orphan_removes_children_removed_from_collection(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        cascade_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = cascade_demo.TeamCascade(name="기획팀")
            member = cascade_demo.MemberCascadeTeam(name="강동원")
            team.members = [member]
            session.add(team)
            session.commit()

            team.members.remove(member)
            session.commit()

            assert session.query(cascade_demo.MemberCascadeTeam).filter_by(name="강동원").first() is None
