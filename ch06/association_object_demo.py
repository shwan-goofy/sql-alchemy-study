"""6.3(2) 다대다: 연관관계 객체 방식 - Order <-> Item (경유: OrderItem)."""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Item(Base):
    __tablename__ = "item"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[int] = mapped_column()


class OrderItem(Base):
    """Order와 Item의 다대다 관계를, 수량/가격 데이터를 가진 도메인 객체로 표현한다."""

    __tablename__ = "order_item"

    order_id: Mapped[int] = mapped_column(ForeignKey("order.id"), primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("item.id"), primary_key=True)
    order_price: Mapped[int] = mapped_column()
    count: Mapped[int] = mapped_column()

    order: Mapped["Order"] = relationship(back_populates="order_items")
    item: Mapped["Item"] = relationship()


class Order(Base):
    __tablename__ = "order"

    id: Mapped[int] = mapped_column(primary_key=True)

    order_items: Mapped[list["OrderItem"]] = relationship(back_populates="order")

    def add_item(self, item: Item, count: int) -> None:
        self.order_items.append(OrderItem(item=item, order_price=item.price, count=count))


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        book = Item(name="파이썬 입문서", price=19_800)
        keyboard = Item(name="기계식 키보드", price=89_000)

        order = Order()
        order.add_item(book, count=2)
        order.add_item(keyboard, count=1)

        session.add(order)
        session.commit()

        found_order = session.query(Order).filter_by(id=order.id).one()
        for order_item in found_order.order_items:
            print(f"{order_item.item.name} x{order_item.count} @ {order_item.order_price}원")


if __name__ == "__main__":
    run_demo()
