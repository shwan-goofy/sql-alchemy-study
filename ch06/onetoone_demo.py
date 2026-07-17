"""6.2 일대일 관계: Member <-> Locker."""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Locker(Base):
    __tablename__ = "locker"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    member: Mapped["Member | None"] = relationship(back_populates="locker")


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    locker_id: Mapped[int | None] = mapped_column(ForeignKey("locker.id"), unique=True)

    locker: Mapped["Locker | None"] = relationship(back_populates="member")


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        locker = Locker(name="1번 사물함")
        member = Member(name="김철수", locker=locker)
        session.add(member)
        session.commit()

        found_member = session.query(Member).filter_by(name="김철수").one()
        print("member.locker.name:", found_member.locker.name)

        found_locker = session.query(Locker).filter_by(name="1번 사물함").one()
        print("locker.member.name:", found_locker.member.name)


if __name__ == "__main__":
    run_demo()
