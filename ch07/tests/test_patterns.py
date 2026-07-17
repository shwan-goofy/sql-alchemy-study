"""ch07 자주 쓰는 패턴(@validates, hybrid_property) 예제 검증."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from ch07 import validates_demo


class TestValidatesPattern:
    def test_valid_member_is_saved(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        validates_demo.Base.metadata.create_all(engine)

        with Session(engine) as session:
            member = validates_demo.Member(
                email="kim@example.com", age=20, first_name="철수", last_name="김"
            )
            session.add(member)
            session.commit()

            assert member.email == "kim@example.com"
            assert member.full_name == "김철수"

    def test_invalid_email_raises(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        validates_demo.Base.metadata.create_all(engine)

        with Session(engine):
            member = validates_demo.Member(
                email="kim@example.com", age=20, first_name="철수", last_name="김"
            )
            with pytest.raises(ValueError):
                member.email = "잘못된-이메일"

    def test_negative_age_raises(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        validates_demo.Base.metadata.create_all(engine)

        with Session(engine):
            with pytest.raises(ValueError):
                validates_demo.Member(
                    email="kim@example.com", age=-1, first_name="철수", last_name="김"
                )
