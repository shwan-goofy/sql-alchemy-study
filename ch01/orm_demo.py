"""1.3 raw_sqlite_demo.py와 동일한 기능을 SQLAlchemy ORM으로 구현한 예제.

SQL 문자열, row 파싱 코드가 사라지고 객체(Member)를 그대로 다루게 된다.
"""

from sqlalchemy import Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker
from sqlalchemy import create_engine


class Base(DeclarativeBase):
    pass


class Member(Base):
    __tablename__ = "member"

    member_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    age: Mapped[int] = mapped_column(Integer)

    def __repr__(self) -> str:
        return f"Member(member_id={self.member_id!r}, name={self.name!r}, age={self.age!r})"


def run_demo() -> None:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        session.add(Member(member_id=1, name="김철수", age=20))
        session.commit()

        member = session.get(Member, 1)
        print("등록 직후:", member)
        print(id(member))

        member.age = 21
        session.commit()
        print("수정 직후:", session.get(Member, 1))
        print(id(member))

        session.delete(member)
        session.commit()
        print("삭제 직후:", session.get(Member, 1))


if __name__ == "__main__":
    run_demo()
