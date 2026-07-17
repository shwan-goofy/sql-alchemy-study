"""4장 자주 쓰는 패턴: default vs server_default, __table_args__ 제약조건."""

from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    Index,
    String,
    UniqueConstraint,
    create_engine,
    func,
    text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class Coupon(Base):
    __tablename__ = "coupon"
    __table_args__ = (
        UniqueConstraint("code", name="uq_coupon_code"),
        CheckConstraint("discount_percent BETWEEN 0 AND 100", name="ck_coupon_discount_range"),
        Index("ix_coupon_code_active", "code", "is_active"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20))
    discount_percent: Mapped[int] = mapped_column(default=0)

    # default: 파이썬이 INSERT 시점에 값을 계산해서 함께 보낸다.
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    # server_default: DB에게 "기본값 계산"을 맡긴다. INSERT 문에 값이 빠져도 DB가 채운다.
    is_active: Mapped[bool] = mapped_column(server_default=text("1"))
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now())


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        coupon = Coupon(code="WELCOME10", discount_percent=10)
        session.add(coupon)
        session.commit()

        loaded = session.get(Coupon, coupon.id)
        print("created_at (파이썬 default):", loaded.created_at)
        print("is_active (server_default):", loaded.is_active)
        print("updated_at (server_default):", loaded.updated_at)

        try:
            session.add(Coupon(code="WELCOME10", discount_percent=20))
            session.commit()
        except Exception as exc:
            session.rollback()
            print("UniqueConstraint 위반으로 거부됨:", type(exc).__name__)

        try:
            session.add(Coupon(code="OVER100", discount_percent=999))
            session.commit()
        except Exception as exc:
            session.rollback()
            print("CheckConstraint 위반으로 거부됨:", type(exc).__name__)


if __name__ == "__main__":
    run_demo()
