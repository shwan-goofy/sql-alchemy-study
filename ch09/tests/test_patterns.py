"""ch09 자주 쓰는 패턴(Enum 값 타입, TypeDecorator) 검증."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch09.type_decorator_demo import Base, Member, MemberGrade


class TestTypeDecoratorPatterns:
    def test_enum_column_restricts_and_restores_python_type(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member = Member(name="김철수", grade=MemberGrade.VIP, email="a@test.com")
            session.add(member)
            session.commit()
            member_id = member.id

        with SessionLocal() as session:
            member = session.get(Member, member_id)

            assert member.grade == MemberGrade.VIP
            assert isinstance(member.grade, MemberGrade)

    def test_default_grade_is_basic(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member = Member(name="박민수", email="b@test.com")
            session.add(member)
            session.commit()
            member_id = member.id

        with SessionLocal() as session:
            member = session.get(Member, member_id)
            assert member.grade == MemberGrade.BASIC

    def test_type_decorator_lowercases_email_on_save(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member = Member(name="최지우", grade=MemberGrade.GOLD, email="ChulSoo@Example.COM")
            session.add(member)
            session.commit()
            member_id = member.id

        with SessionLocal() as session:
            member = session.get(Member, member_id)
            assert member.email == "chulsoo@example.com"
