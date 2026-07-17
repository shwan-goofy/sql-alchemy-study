"""ch04 매핑 예제 검증."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from ch04.column_types_demo import Base as ColumnTypesBase
from ch04.column_types_demo import OrderStatus, Sample
from ch04.imperative_demo import build_imperative_member_class
from ch04.pk_strategy_demo import AssignedMember, AutoIncrementMember
from ch04.pk_strategy_demo import Base as PkBase
from ch04.schema_demo import Base as SchemaBase
from ch04.schema_demo import Member


class TestImperativeMapping:
    def test_imperative_mapped_class_round_trips(self) -> None:
        MemberClass, mapper_registry = build_imperative_member_class()
        engine = create_engine("sqlite://", echo=False)
        mapper_registry.metadata.create_all(engine)

        with Session(engine) as session:
            session.add(MemberClass(name="김철수"))
            session.commit()

            found = session.query(MemberClass).first()

            assert found.name == "김철수"
            assert found.id is not None


class TestSchemaGeneration:
    def test_create_all_creates_table_matching_declarative_mapping(self) -> None:
        engine = create_engine("sqlite://", echo=False)

        SchemaBase.metadata.create_all(engine)

        column_names = {column.name for column in Member.__table__.columns}
        assert column_names == {"id", "name"}


class TestPkStrategy:
    def test_autoincrement_pk_is_assigned_after_flush(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        PkBase.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member1 = AutoIncrementMember(name="김철수")
            member2 = AutoIncrementMember(name="이영희")
            session.add_all([member1, member2])
            session.commit()

            assert member1.id != member2.id
            assert member1.id is not None

    def test_assigned_pk_keeps_given_value(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        PkBase.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            session.add(AssignedMember(id="M-2024-001", name="박영수"))
            session.commit()

            found = session.get(AssignedMember, "M-2024-001")
            assert found.name == "박영수"


class TestColumnTypes:
    def test_column_types_round_trip(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        ColumnTypesBase.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            sample = Sample(
                description="샘플 상품 설명",
                price=Decimal("19900.50"),
                status=OrderStatus.ORDERED,
                thumbnail=b"\x89PNG",
                extra={"tags": ["python", "orm"]},
            )
            session.add(sample)
            session.commit()

            loaded = session.get(Sample, sample.id)

            assert loaded.price == Decimal("19900.50")
            assert isinstance(loaded.created_at, datetime)
            assert loaded.status is OrderStatus.ORDERED
            assert loaded.thumbnail == b"\x89PNG"
            assert loaded.extra == {"tags": ["python", "orm"]}
