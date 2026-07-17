"""7.1 Concrete Table Inheritance: 자식마다 완전히 독립된 테이블."""

from sqlalchemy import String, create_engine
from sqlalchemy.ext.declarative import AbstractConcreteBase
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class Item(AbstractConcreteBase, Base):
    """공통 인터페이스 역할만 하며, 그 자체로는 테이블을 갖지 않는다."""

    strict_attrs = True


class Book(Item):
    __tablename__ = "concrete_book"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[int] = mapped_column()
    author: Mapped[str] = mapped_column(String(50))

    __mapper_args__ = {"polymorphic_identity": "book", "concrete": True}


class Album(Item):
    __tablename__ = "concrete_album"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[int] = mapped_column()
    artist: Mapped[str] = mapped_column(String(50))

    __mapper_args__ = {"polymorphic_identity": "album", "concrete": True}


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        session.add_all(
            [
                Book(name="자바 ORM 표준 JPA 프로그래밍", price=36_000, author="김영한"),
                Album(name="추억의 앨범", price=15_000, artist="아이유"),
            ]
        )
        session.commit()

        # Item으로 전체를 조회하면 내부적으로 UNION 쿼리가 실행된다.
        for item in session.query(Item).all():
            print(type(item).__name__, item.name, item.price)


if __name__ == "__main__":
    run_demo()
