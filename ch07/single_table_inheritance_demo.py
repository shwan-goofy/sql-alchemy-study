"""7.1 Single Table Inheritance: 테이블 하나에 모든 하위 타입 컬럼을 통합."""

from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class Item(Base):
    __tablename__ = "single_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[int] = mapped_column()
    type: Mapped[str] = mapped_column(String(20))
    author: Mapped[str | None] = mapped_column(String(50), nullable=True)
    artist: Mapped[str | None] = mapped_column(String(50), nullable=True)

    __mapper_args__ = {
        "polymorphic_on": "type",
        "polymorphic_identity": "item",
    }


class Book(Item):
    __mapper_args__ = {"polymorphic_identity": "book"}


class Album(Item):
    __mapper_args__ = {"polymorphic_identity": "album"}


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=True)
    Base.metadata.create_all(engine)  # echo 로그에서 테이블이 1개뿐임을 확인
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        session.add_all(
            [
                Book(name="자바 ORM 표준 JPA 프로그래밍", price=36_000, author="김영한"),
                Album(name="추억의 앨범", price=15_000, artist="아이유"),
            ]
        )
        session.commit()

        book = session.query(Book).one()
        print("Book의 artist 컬럼 값 (사용하지 않는 컬럼):", book.artist)


if __name__ == "__main__":
    run_demo()
