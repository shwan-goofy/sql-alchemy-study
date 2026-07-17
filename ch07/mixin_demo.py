"""7.2 Mixin: 여러 클래스에 공통 컬럼(생성/수정일시)을 재사용."""

from datetime import datetime

from sqlalchemy import DateTime, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )


class Member(TimestampMixin, Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))


class Team(TimestampMixin, Base):
    __tablename__ = "team"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)

    print("member 테이블 컬럼:", [c.name for c in Member.__table__.columns])
    print("team 테이블 컬럼:", [c.name for c in Team.__table__.columns])

    SessionLocal = sessionmaker(bind=engine)
    with SessionLocal() as session:
        member = Member(name="김철수")
        session.add(member)
        session.commit()
        print("자동 생성된 created_at:", member.created_at)

        member.name = "김철수(수정)"
        session.commit()
        print("자동 갱신된 updated_at != created_at ?", member.updated_at != member.created_at)


if __name__ == "__main__":
    run_demo()
