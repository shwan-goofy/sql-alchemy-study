"""10.2, 10.3, 10.4 ORM 2.0 스타일 쿼리, 파라미터 바인딩, 페이징."""

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from ch10.models import Base, Member
from ch10.seed import seed


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        seed(session)

        # 10.2 ORM 2.0 스타일: 엔티티 전체 조회
        stmt = select(Member).where(Member.age >= 22)
        members = session.scalars(stmt).all()
        print("age >= 22:", [m.name for m in members])

        # 10.2 필요한 컬럼만 튜플로 조회
        stmt = select(Member.name, Member.age).where(Member.age >= 22)
        rows = session.execute(stmt).all()
        print("이름, 나이 튜플:", rows)

        # 10.3 파라미터 바인딩: 악의적인 문자열도 값으로만 처리된다
        malicious_name = "김철수'; DROP TABLE member; --"
        stmt = select(Member).where(Member.name == malicious_name)
        result = session.scalars(stmt).all()
        print("악의적인 입력으로 조회한 결과 (당연히 없음):", result)

        # member 테이블이 여전히 살아있는지 확인 (DROP TABLE이 실행되지 않았음)
        member_count = session.scalar(select(func.count()).select_from(Member))
        print("member 테이블의 남은 row 수 (DROP TABLE이 실행되지 않았음):", member_count)

        # 10.4 페이징
        stmt = select(Member).order_by(Member.id).limit(2).offset(1)
        page = session.scalars(stmt).all()
        print("2번째 페이지 (id 기준, limit=2, offset=1):", [m.name for m in page])


if __name__ == "__main__":
    run_demo()
