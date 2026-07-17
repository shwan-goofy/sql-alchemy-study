"""9장 패턴: Enum 값 타입, TypeDecorator로 저장 전/후 자동 변환하기."""

from enum import Enum as PyEnum

from sqlalchemy import Enum, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from sqlalchemy.types import TypeDecorator


class Base(DeclarativeBase):
    pass


class MemberGrade(str, PyEnum):
    """회원 등급 - "이 3개 문자열 중 하나만 허용"이라는 규칙 자체가 값 타입이다."""

    BASIC = "BASIC"
    GOLD = "GOLD"
    VIP = "VIP"


class LowercaseEmail(TypeDecorator):
    """저장 전에는 소문자로 바꾸고, DB에는 순수 문자열(String)로 저장하는 커스텀 값 타입."""

    impl = String(120)
    cache_ok = True

    def process_bind_param(self, value: str | None, dialect) -> str | None:
        """파이썬 값 -> DB에 실제로 보낼 값. INSERT/UPDATE 직전에 호출된다."""
        if value is None:
            return None
        return value.lower()

    def process_result_value(self, value: str | None, dialect) -> str | None:
        """DB에서 읽은 값 -> 파이썬 값. SELECT 결과를 객체에 채울 때 호출된다."""
        if value is None:
            return None
        return value.lower()


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    grade: Mapped[MemberGrade] = mapped_column(Enum(MemberGrade), default=MemberGrade.BASIC)
    email: Mapped[str] = mapped_column(LowercaseEmail)


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        member = Member(name="김철수", grade=MemberGrade.VIP, email="ChulSoo@Example.COM")
        session.add(member)
        session.commit()
        member_id = member.id

    with SessionLocal() as session:
        member = session.get(Member, member_id)
        print("등급:", member.grade, "/ 파이썬 타입:", type(member.grade))
        print("이메일 (자동 소문자 변환됨):", member.email)


if __name__ == "__main__":
    run_demo()
