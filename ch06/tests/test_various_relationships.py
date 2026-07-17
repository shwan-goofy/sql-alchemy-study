"""ch06 다양한 연관관계 매핑 예제 검증."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch06 import association_object_demo, association_table_demo, onetoone_demo


class TestOneToOne:
    def test_bidirectional_lookup_and_unique_constraint(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        onetoone_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            locker = onetoone_demo.Locker(name="1번 사물함")
            member = onetoone_demo.Member(name="김철수", locker=locker)
            session.add(member)
            session.commit()

            found_member = session.query(onetoone_demo.Member).filter_by(name="김철수").one()
            found_locker = session.query(onetoone_demo.Locker).filter_by(name="1번 사물함").one()

            assert found_member.locker.name == "1번 사물함"
            assert found_locker.member.name == "김철수"

    def test_locker_can_only_be_assigned_to_one_member(self) -> None:
        import pytest

        engine = create_engine("sqlite://", echo=False)
        onetoone_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            locker = onetoone_demo.Locker(name="1번 사물함")
            session.add_all(
                [
                    onetoone_demo.Member(name="김철수", locker_id=None),
                    locker,
                ]
            )
            session.flush()
            session.add(onetoone_demo.Member(name="이영희", locker_id=locker.id))
            session.flush()

            with pytest.raises(Exception):
                session.add(onetoone_demo.Member(name="박영수", locker_id=locker.id))
                session.flush()


class TestAssociationTable:
    def test_pure_many_to_many_via_secondary_table(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        association_table_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            book_category = association_table_demo.Category(name="도서")
            electronics_category = association_table_demo.Category(name="전자제품")
            item = association_table_demo.Item(name="파이썬 입문서")
            item.categories.extend([book_category, electronics_category])

            session.add(item)
            session.commit()

            found_item = session.query(association_table_demo.Item).filter_by(name="파이썬 입문서").one()
            found_category = session.query(association_table_demo.Category).filter_by(name="도서").one()

            assert {c.name for c in found_item.categories} == {"도서", "전자제품"}
            assert [i.name for i in found_category.items] == ["파이썬 입문서"]


class TestAssociationObject:
    def test_many_to_many_with_extra_columns_via_association_object(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        association_object_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            book = association_object_demo.Item(name="파이썬 입문서", price=19_800)
            keyboard = association_object_demo.Item(name="기계식 키보드", price=89_000)

            order = association_object_demo.Order()
            order.add_item(book, count=2)
            order.add_item(keyboard, count=1)

            session.add(order)
            session.commit()

            found_order = session.query(association_object_demo.Order).filter_by(id=order.id).one()
            items_by_name = {oi.item.name: (oi.count, oi.order_price) for oi in found_order.order_items}

            assert items_by_name == {
                "파이썬 입문서": (2, 19_800),
                "기계식 키보드": (1, 89_000),
            }
