"""4.2, 4.3 Table/Column 매핑과 metadata.create_all() 동작 확인."""

from sqlalchemy import String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))


def run_demo() -> None:
    print("매핑된 테이블 이름:", Member.__table__.name)
    for column in Member.__table__.columns:
        print(f" - {column.name}: {column.type} (nullable={column.nullable})")

    engine = create_engine("sqlite://", echo=True)
    Base.metadata.create_all(engine)  # 아래 echo 로그에서 CREATE TABLE 확인


if __name__ == "__main__":
    run_demo()
