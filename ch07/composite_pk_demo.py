"""7.3 복합 기본키(Composite PK)와 대리 키(surrogate key) 방식 비교."""

from sqlalchemy import ForeignKey, UniqueConstraint, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class Item(Base):
    __tablename__ = "item"

    id: Mapped[int] = mapped_column(primary_key=True)


class Order(Base):
    __tablename__ = "order"

    id: Mapped[int] = mapped_column(primary_key=True)


class OrderItemComposite(Base):
    """(order_id, item_id) 조합 자체를 PK로 사용하는 방식."""

    __tablename__ = "order_item_composite"

    order_id: Mapped[int] = mapped_column(ForeignKey("order.id"), primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("item.id"), primary_key=True)
    count: Mapped[int] = mapped_column()


class OrderItemSurrogate(Base):
    """자동증가 id를 대리 키로 두고, (order_id, item_id)엔 UNIQUE만 거는 방식."""

    __tablename__ = "order_item_surrogate"
    __table_args__ = (UniqueConstraint("order_id", "item_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("order.id"))
    item_id: Mapped[int] = mapped_column(ForeignKey("item.id"))
    count: Mapped[int] = mapped_column()


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        order = Order()
        item = Item()
        session.add_all([order, item])
        session.flush()

        session.add(OrderItemComposite(order_id=order.id, item_id=item.id, count=3))
        session.add(OrderItemSurrogate(order_id=order.id, item_id=item.id, count=3))
        session.commit()

        composite = session.get(OrderItemComposite, (order.id, item.id))
        print("복합 PK로 조회:", composite.count)

        surrogate = session.query(OrderItemSurrogate).filter_by(order_id=order.id, item_id=item.id).one()
        print("대리 키 방식, 실제 PK:", surrogate.id, "count:", surrogate.count)


if __name__ == "__main__":
    run_demo()
