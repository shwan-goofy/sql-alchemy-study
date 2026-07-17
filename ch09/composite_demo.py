"""9.2, 9.3 Composite 타입과 불변/값 비교."""

from dataclasses import dataclass

from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, composite, mapped_column, sessionmaker

from ch09.query_counter import count_queries


class Base(DeclarativeBase):
    pass


@dataclass(frozen=True)
class Address:
    city: str
    street: str
    zipcode: str


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    city: Mapped[str] = mapped_column(String(50))
    street: Mapped[str] = mapped_column(String(100))
    zipcode: Mapped[str] = mapped_column(String(10))

    address: Mapped[Address] = composite(Address, "city", "street", "zipcode")


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        member = Member(name="김철수", address=Address("서울", "테헤란로", "06124"))
        session.add(member)
        session.commit()
        member_id = member.id

    with SessionLocal() as session:
        member = session.get(Member, member_id)
        print("컬럼으로 접근:", member.city, member.street, member.zipcode)
        print("Composite 객체로 접근:", member.address)

        with count_queries(engine) as statements:
            member.address = Address("서울", "테헤란로", "06124")  # 완전히 같은 값
            session.commit()
        print("같은 값 재대입 시 UPDATE 실행 여부:", any("UPDATE" in s for s in statements))

        with count_queries(engine) as statements:
            member.address = Address("부산", "해운대로", "48099")  # 다른 값
            session.commit()
        print("다른 값 대입 시 UPDATE 실행 여부:", any("UPDATE" in s for s in statements))

        a1 = Address("서울", "테헤란로", "06124")
        a2 = Address("서울", "테헤란로", "06124")
        print("동일한 값의 Address, is 비교:", a1 is a2, "/ == 비교:", a1 == a2)


if __name__ == "__main__":
    run_demo()
