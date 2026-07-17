"""자주 쓰는 패턴: @validates()로 값 검증, @hybrid_property로 계산된 속성 노출."""

from sqlalchemy import Integer, String, create_engine
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, validates


class Base(DeclarativeBase):
    pass


class Member(Base):
    __tablename__ = "validated_member"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(100))
    age: Mapped[int] = mapped_column(Integer)
    first_name: Mapped[str] = mapped_column(String(50))
    last_name: Mapped[str] = mapped_column(String(50))

    @validates("email")
    def validate_email(self, key: str, value: str) -> str:
        # key에는 검증 대상 컬럼명("email")이 그대로 들어온다. 컬럼이 여러 개일 때 분기하는 용도.
        if "@" not in value:
            raise ValueError(f"'{value}'는 올바른 이메일 형식이 아니다")
        return value

    @validates("age")
    def validate_age(self, key: str, value: int) -> int:
        if value < 0:
            raise ValueError("나이는 음수가 될 수 없다")
        return value

    @hybrid_property
    def full_name(self) -> str:
        # 파이썬 객체에서 member.full_name 으로 바로 접근 가능 (DB 컬럼이 아니라 계산값)
        return f"{self.last_name}{self.first_name}"


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        member = Member(email="kim@example.com", age=20, first_name="철수", last_name="김")
        session.add(member)
        session.commit()

        print("검증 통과 후 저장된 이메일:", member.email)
        print("hybrid_property로 계산된 이름:", member.full_name)

        try:
            member.email = "잘못된-이메일"
        except ValueError as e:
            print("이메일 검증 실패:", e)

        try:
            member.age = -5
        except ValueError as e:
            print("나이 검증 실패:", e)


if __name__ == "__main__":
    run_demo()
