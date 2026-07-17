"""ch09 값 타입 예제 검증."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch09.composite_demo import Address
from ch09.composite_demo import Base as CompositeBase
from ch09.composite_demo import Member as CompositeMember
from ch09.query_counter import count_queries
from ch09.value_collection_demo import Base as CollectionBase
from ch09.value_collection_demo import FavoriteFood
from ch09.value_collection_demo import Member as CollectionMember


class TestComposite:
    def test_composite_reads_reflect_individual_columns(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        CompositeBase.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member = CompositeMember(name="김철수", address=Address("서울", "테헤란로", "06124"))
            session.add(member)
            session.commit()
            member_id = member.id

        with SessionLocal() as session:
            member = session.get(CompositeMember, member_id)

            assert member.city == "서울"
            assert member.address == Address("서울", "테헤란로", "06124")

    def test_value_equality_prevents_unnecessary_update(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        CompositeBase.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member = CompositeMember(name="김철수", address=Address("서울", "테헤란로", "06124"))
            session.add(member)
            session.commit()
            member_id = member.id

        with SessionLocal() as session:
            member = session.get(CompositeMember, member_id)

            with count_queries(engine) as statements:
                member.address = Address("서울", "테헤란로", "06124")
                session.commit()

            assert not any("UPDATE" in s for s in statements)

    def test_different_value_triggers_update(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        CompositeBase.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member = CompositeMember(name="김철수", address=Address("서울", "테헤란로", "06124"))
            session.add(member)
            session.commit()
            member_id = member.id

        with SessionLocal() as session:
            member = session.get(CompositeMember, member_id)

            with count_queries(engine) as statements:
                member.address = Address("부산", "해운대로", "48099")
                session.commit()

            assert any("UPDATE" in s for s in statements)

    def test_address_equality_is_value_based(self) -> None:
        a1 = Address("서울", "테헤란로", "06124")
        a2 = Address("서울", "테헤란로", "06124")

        assert a1 is not a2
        assert a1 == a2


class TestValueCollection:
    def test_association_proxy_behaves_like_string_list(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        CollectionBase.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member = CollectionMember(name="김철수")
            member.favorite_food_names.append("떡볶이")
            member.favorite_food_names.append("치킨")
            session.add(member)
            session.commit()
            member_id = member.id

        with SessionLocal() as session:
            member = session.get(CollectionMember, member_id)

            assert member.favorite_food_names == ["떡볶이", "치킨"]

    def test_removing_from_collection_deletes_orphan_row(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        CollectionBase.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            member = CollectionMember(name="김철수")
            member.favorite_food_names.append("떡볶이")
            member.favorite_food_names.append("치킨")
            session.add(member)
            session.commit()
            member_id = member.id

        with SessionLocal() as session:
            member = session.get(CollectionMember, member_id)
            member.favorite_food_names.remove("떡볶이")
            session.commit()

        with SessionLocal() as session:
            assert session.query(FavoriteFood).count() == 1
