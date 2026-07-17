"""ch04 자주 쓰는 패턴 예제 검증."""

from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from ch04.patterns_demo import Base, Coupon


class TestDefaultVsServerDefault:
    def test_python_default_and_server_default_are_filled(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            coupon = Coupon(code="WELCOME10", discount_percent=10)
            session.add(coupon)
            session.commit()

            loaded = session.get(Coupon, coupon.id)

            assert isinstance(loaded.created_at, datetime)
            assert loaded.is_active is True
            assert isinstance(loaded.updated_at, datetime)


class TestTableArgsConstraints:
    def test_unique_constraint_rejects_duplicate_code(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            session.add(Coupon(code="DUP", discount_percent=10))
            session.commit()

            session.add(Coupon(code="DUP", discount_percent=20))
            with pytest.raises(IntegrityError):
                session.commit()

    def test_check_constraint_rejects_out_of_range_discount(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            session.add(Coupon(code="OVER100", discount_percent=999))
            with pytest.raises(IntegrityError):
                session.commit()
