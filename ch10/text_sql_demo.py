"""10.8 네이티브 SQL: text()와 바인드 파라미터."""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from ch10.models import Base
from ch10.seed import seed


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        seed(session)

        stmt = text("SELECT name, age FROM member WHERE age >= :min_age ORDER BY age")
        rows = session.execute(stmt, {"min_age": 22}).all()
        print("text()로 조회한 결과:", rows)


if __name__ == "__main__":
    run_demo()
