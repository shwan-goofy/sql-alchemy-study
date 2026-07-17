"""6.3(1) 다대다: 순수 연결 테이블(secondary) 방식 - Item <-> Category."""

from sqlalchemy import Column, ForeignKey, String, Table, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


item_category = Table(
    "item_category",
    Base.metadata,
    Column("item_id", ForeignKey("item.id"), primary_key=True),
    Column("category_id", ForeignKey("category.id"), primary_key=True),
)


class Item(Base):
    __tablename__ = "item"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))

    categories: Mapped[list["Category"]] = relationship(
        secondary=item_category, back_populates="items"
    )


class Category(Base):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    items: Mapped[list["Item"]] = relationship(secondary=item_category, back_populates="categories")


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        book_category = Category(name="도서")
        electronics_category = Category(name="전자제품")
        item = Item(name="파이썬 입문서")

        item.categories.append(book_category)
        item.categories.append(electronics_category)

        session.add(item)
        session.commit()

        found_item = session.query(Item).filter_by(name="파이썬 입문서").one()
        print("item의 카테고리들:", [c.name for c in found_item.categories])

        found_category = session.query(Category).filter_by(name="도서").one()
        print("'도서' 카테고리의 상품들:", [i.name for i in found_category.items])


if __name__ == "__main__":
    run_demo()
