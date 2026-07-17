"""7.1 Joined Table Inheritance: Item(부모)과 Book/Album/Movie(자식)."""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class Item(Base):
    __tablename__ = "item"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[int] = mapped_column()
    type: Mapped[str] = mapped_column(String(20))

    __mapper_args__ = {
        "polymorphic_on": "type",
        "polymorphic_identity": "item",
    }


class Book(Item):
    __tablename__ = "book"

    id: Mapped[int] = mapped_column(ForeignKey("item.id"), primary_key=True)
    author: Mapped[str] = mapped_column(String(50))

    __mapper_args__ = {"polymorphic_identity": "book"}


class Album(Item):
    __tablename__ = "album"

    id: Mapped[int] = mapped_column(ForeignKey("item.id"), primary_key=True)
    artist: Mapped[str] = mapped_column(String(50))

    __mapper_args__ = {"polymorphic_identity": "album"}


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        session.add_all(
            [
                Book(name="자바 ORM 표준 JPA 프로그래밍", price=36_000, author="김영한"),
                Album(name="추억의 앨범", price=15_000, artist="아이유"),
            ]
        )
        session.commit()

        # 부모 타입으로 전체 조회하면 다형적으로 하위 타입 인스턴스가 그대로 나온다.
        for item in session.query(Item).all():
            print(type(item).__name__, item.name, item.price)

        book = session.query(Book).one()
        print("Book 전용 필드:", book.author)


if __name__ == "__main__":
    run_demo()
