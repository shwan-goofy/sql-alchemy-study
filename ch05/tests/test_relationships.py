"""ch05 연관관계 매핑 기초 예제 검증."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch05 import (
    step1_fk_only,
    step2_relationship,
    step3_back_populates,
    step4_ownership,
    step5_convenience_method,
)


class TestStep1FkOnly:
    def test_team_id_requires_separate_query_to_get_team_name(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        step1_fk_only.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = step1_fk_only.Team(name="개발팀")
            session.add(team)
            session.flush()
            session.add(step1_fk_only.Member(name="김철수", team_id=team.id))
            session.commit()

            member = session.query(step1_fk_only.Member).filter_by(name="김철수").one()

            assert member.team_id == team.id
            assert not hasattr(member, "team")


class TestStep2Relationship:
    def test_member_team_navigates_without_manual_requery(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        step2_relationship.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = step2_relationship.Team(name="개발팀")
            session.add(team)
            session.flush()
            session.add(step2_relationship.Member(name="김철수", team_id=team.id))
            session.commit()

            member = session.query(step2_relationship.Member).filter_by(name="김철수").one()

            assert member.team.name == "개발팀"


class TestStep3BackPopulates:
    def test_setting_owning_side_updates_other_side_in_memory(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        step3_back_populates.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = step3_back_populates.Team(name="개발팀")
            member = step3_back_populates.Member(name="김철수")

            member.team = team

            assert member in team.members

            session.add(member)
            session.commit()


class TestStep4Ownership:
    def test_non_fk_side_only_syncs_after_flush(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        step4_ownership.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            team = step4_ownership.Team(name="개발팀")
            member = step4_ownership.Member(name="김철수")

            team.members.append(member)
            session.add(team)

            assert member.team_id is None
            assert member.team is None

            session.flush()

            assert member.team_id == team.id
            assert member.team is team


class TestStep5ConvenienceMethod:
    def test_change_team_keeps_both_sides_consistent(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        step5_convenience_method.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            dev_team = step5_convenience_method.Team(name="개발팀")
            design_team = step5_convenience_method.Team(name="디자인팀")
            member = step5_convenience_method.Member(name="김철수")

            member.change_team(dev_team)
            assert member in dev_team.members

            member.change_team(design_team)
            assert member not in dev_team.members
            assert member in design_team.members

            session.add_all([dev_team, design_team, member])
            session.commit()

            assert session.get(step5_convenience_method.Member, member.id).team_id == design_team.id
