"""2.3 Engine 설정, 2.6 Session 생성.

`build_engine()`은 접속 URL만 바꾸면 SQLite 파일/메모리 DB 어느 쪽이든
동일한 방식으로 Engine을 만들 수 있음을 보여준다.
"""

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool


def build_engine(url: str, *, echo: bool = True) -> Engine:
    if url == "sqlite://":
        # 인메모리 SQLite는 커넥션마다 새 DB가 생성되므로,
        # 하나의 커넥션을 계속 재사용하도록 StaticPool을 사용한다.
        return create_engine(
            url,
            echo=echo,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    return create_engine(url, echo=echo)


def build_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine)
