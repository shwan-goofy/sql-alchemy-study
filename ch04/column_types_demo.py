"""4.5 컬럼 타입 레퍼런스: 주요 타입을 저장하고 다시 읽어와 확인한다."""

from datetime import datetime
from decimal import Decimal
from enum import Enum as PyEnum

from sqlalchemy import JSON, Boolean, DateTime, Enum, LargeBinary, Numeric, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class OrderStatus(str, PyEnum):
    ORDERED = "ORDERED"
    CANCELED = "CANCELED"


class Sample(Base):
    __tablename__ = "sample"

    id: Mapped[int] = mapped_column(primary_key=True)
    description: Mapped[str] = mapped_column(Text)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus))
    thumbnail: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    extra: Mapped[dict] = mapped_column(JSON, default=dict)


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        sample = Sample(
            description="샘플 상품 설명" * 10,
            price=Decimal("19900.50"),
            status=OrderStatus.ORDERED,
            thumbnail=b"\x89PNG...",
            extra={"tags": ["python", "orm"]},
        )
        session.add(sample)
        session.commit()

        loaded = session.get(Sample, sample.id)
        print("price 타입:", type(loaded.price), loaded.price)
        print("created_at 타입:", type(loaded.created_at))
        print("status 타입:", type(loaded.status), loaded.status)
        print("thumbnail 타입:", type(loaded.thumbnail))
        print("extra 타입:", type(loaded.extra), loaded.extra)


if __name__ == "__main__":
    run_demo()
