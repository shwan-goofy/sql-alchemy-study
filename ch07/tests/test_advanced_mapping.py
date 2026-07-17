"""ch07 고급 매핑 예제 검증."""

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from ch07 import (
    composite_pk_demo,
    concrete_inheritance_demo,
    joined_inheritance_demo,
    mixin_demo,
    multi_table_demo,
    single_table_inheritance_demo,
)


class TestJoinedInheritance:
    def test_subclasses_have_own_tables_and_polymorphic_query_works(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        joined_inheritance_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            session.add_all(
                [
                    joined_inheritance_demo.Book(name="JPA책", price=36_000, author="김영한"),
                    joined_inheritance_demo.Album(name="앨범", price=15_000, artist="아이유"),
                ]
            )
            session.commit()

            items = session.query(joined_inheritance_demo.Item).order_by(
                joined_inheritance_demo.Item.id
            ).all()

            assert {type(item).__name__ for item in items} == {"Book", "Album"}


class TestSingleTableInheritance:
    def test_all_subtypes_share_one_physical_table(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        single_table_inheritance_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            session.add_all(
                [
                    single_table_inheritance_demo.Book(name="JPA책", price=36_000, author="김영한"),
                    single_table_inheritance_demo.Album(name="앨범", price=15_000, artist="아이유"),
                ]
            )
            session.commit()

            book = session.query(single_table_inheritance_demo.Book).one()

            assert book.artist is None
            assert book.author == "김영한"
            table_names = {t.name for t in single_table_inheritance_demo.Base.metadata.tables.values()}
            assert table_names == {"single_item"}


class TestConcreteInheritance:
    def test_each_subtype_has_independent_table(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        concrete_inheritance_demo.Base.metadata.create_all(engine)

        with Session(engine) as session:
            session.add_all(
                [
                    concrete_inheritance_demo.Book(name="JPA책", price=36_000, author="김영한"),
                    concrete_inheritance_demo.Album(name="앨범", price=15_000, artist="아이유"),
                ]
            )
            session.commit()

            names = {item.name for item in session.query(concrete_inheritance_demo.Item).all()}

            assert names == {"JPA책", "앨범"}


class TestMixin:
    def test_timestamp_mixin_applies_columns_to_both_classes(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        mixin_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member = mixin_demo.Member(name="김철수")
            session.add(member)
            session.commit()

            assert member.created_at is not None
            assert member.updated_at is not None
            assert "created_at" in mixin_demo.Team.__table__.columns


class TestCompositePk:
    def test_composite_pk_lookup_with_tuple(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        composite_pk_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            order = composite_pk_demo.Order()
            item = composite_pk_demo.Item()
            session.add_all([order, item])
            session.flush()
            session.add(
                composite_pk_demo.OrderItemComposite(order_id=order.id, item_id=item.id, count=3)
            )
            session.commit()

            found = session.get(composite_pk_demo.OrderItemComposite, (order.id, item.id))

            assert found.count == 3

    def test_surrogate_key_enforces_uniqueness(self) -> None:
        import pytest

        engine = create_engine("sqlite://", echo=False)
        composite_pk_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            order = composite_pk_demo.Order()
            item = composite_pk_demo.Item()
            session.add_all([order, item])
            session.flush()
            session.add(
                composite_pk_demo.OrderItemSurrogate(order_id=order.id, item_id=item.id, count=1)
            )
            session.commit()

            session.add(
                composite_pk_demo.OrderItemSurrogate(order_id=order.id, item_id=item.id, count=2)
            )
            with pytest.raises(Exception):
                session.commit()


class TestMultiTableMapping:
    def test_single_class_reads_columns_from_both_tables(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        multi_table_demo.Base.metadata.create_all(engine)

        with engine.begin() as conn:
            conn.execute(multi_table_demo.member_table.insert().values(id=1, name="김철수"))
            conn.execute(
                multi_table_demo.member_detail_table.insert().values(
                    member_id=1, address="서울시 강남구"
                )
            )

        SessionLocal = sessionmaker(bind=engine)
        with SessionLocal() as session:
            member = session.query(multi_table_demo.Member).filter_by(id=1).one()

            assert member.name == "김철수"
            assert member.address == "서울시 강남구"
