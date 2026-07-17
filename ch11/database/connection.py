"""SQLAlchemy 데이터베이스 연결 및 세션 관리.

SQLAlchemy 2.x 스타일의 엔진과 세션 팩토리를 제공한다.
테이블 DDL은 ORM 모델(Base.metadata)을 통해 자동으로 생성된다.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATABASE_URL = "sqlite:///./ch11_app.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """SQLAlchemy ORM 모델의 기반 클래스.

    이 클래스를 상속받는 모든 모델이 Base.metadata에 등록된다.
    """


def get_session() -> Iterator[Session]:
    """데이터베이스 세션을 생성하고 반환한다.

    FastAPI의 Depends()와 함께 사용한다.
    요청이 완료되면 세션을 자동으로 닫는다.

    Yields:
        SQLAlchemy Session 인스턴스.
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def create_tables() -> None:
    """Base에 등록된 모든 ORM 모델에 해당하는 테이블을 생성한다.

    테이블이 이미 존재하면 건너뛴다.
    FastAPI lifespan 이벤트에서 호출한다.
    """
    Base.metadata.create_all(bind=engine)
