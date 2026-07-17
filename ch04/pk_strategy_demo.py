"""4.4 기본 키 전략: autoincrement vs 명시적 지정."""

from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class AutoIncrementMember(Base):
    __tablename__ = "auto_increment_member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))


class AssignedMember(Base):
    __tablename__ = "assigned_member"

    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    name: Mapped[str] = mapped_column(String(50))


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        member1 = AutoIncrementMember(name="김철수")
        member2 = AutoIncrementMember(name="이영희")
        session.add_all([member1, member2])
        session.commit()
        print("autoincrement PK:", member1.id, member2.id)

        assigned = AssignedMember(id="M-2024-001", name="박영수")
        session.add(assigned)
        session.commit()
        print("명시적으로 지정한 PK:", assigned.id)


if __name__ == "__main__":
    run_demo()
