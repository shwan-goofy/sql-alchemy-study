"""7.4 여러 테이블에 하나의 클래스 매핑: join()을 __table__로 지정."""

from sqlalchemy import Column, ForeignKey, Integer, String, Table, create_engine, join
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass


member_table = Table(
    "member",
    Base.metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(50)),
)

member_detail_table = Table(
    "member_detail",
    Base.metadata,
    Column("member_id", ForeignKey("member.id"), primary_key=True),
    Column("address", String(200)),
)

member_join = join(member_table, member_detail_table)


class Member(Base):
    """member, member_detail 두 테이블을 join()한 결과를 하나의 클래스로 매핑한다.

    이미 만들어진 Column 객체를 그대로 속성에 연결하는 방식이라
    (join 대상 테이블이 이미 있으므로) mapped_column()으로 새로 만들지 않는다.
    """

    __table__ = member_join

    id = member_table.c.id
    name = member_table.c.name
    address = member_detail_table.c.address


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with engine.begin() as conn:
        conn.execute(member_table.insert().values(id=1, name="김철수"))
        conn.execute(member_detail_table.insert().values(member_id=1, address="서울시 강남구"))

    with SessionLocal() as session:
        member = session.query(Member).filter_by(id=1).one()
        print("두 테이블의 컬럼을 한 클래스에서:", member.name, member.address)


if __name__ == "__main__":
    run_demo()
