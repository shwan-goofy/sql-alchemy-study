"""9.4 값 타입 컬렉션: 좋아하는 음식 목록을 association_proxy로 문자열처럼 다루기."""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.ext.associationproxy import association_proxy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class FavoriteFood(Base):
    """그 자체로는 식별자가 의미 없는, Member에 종속된 값 타입 컬렉션의 원소."""

    __tablename__ = "favorite_food"

    member_id: Mapped[int] = mapped_column(ForeignKey("member.id"), primary_key=True)
    food_name: Mapped[str] = mapped_column(String(50), primary_key=True)


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    favorite_foods: Mapped[list[FavoriteFood]] = relationship(cascade="all, delete-orphan")
    favorite_food_names: Mapped[list[str]] = association_proxy(
        "favorite_foods",
        "food_name",
        creator=lambda name: FavoriteFood(food_name=name),
    )


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        member = Member(name="김철수")
        member.favorite_food_names.append("떡볶이")
        member.favorite_food_names.append("치킨")
        session.add(member)
        session.commit()
        member_id = member.id

    with SessionLocal() as session:
        member = session.get(Member, member_id)
        print("좋아하는 음식 (문자열 리스트처럼):", member.favorite_food_names)

        member.favorite_food_names.remove("떡볶이")
        session.commit()

    with SessionLocal() as session:
        member = session.get(Member, member_id)
        print("삭제 후 좋아하는 음식:", member.favorite_food_names)
        remaining_rows = session.query(FavoriteFood).count()
        print("favorite_food 테이블에 남은 row 수 (delete-orphan 확인):", remaining_rows)


if __name__ == "__main__":
    run_demo()
