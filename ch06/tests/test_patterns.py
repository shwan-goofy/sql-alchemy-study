"""ch06 자주 쓰는 패턴 예제 검증."""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ch06 import self_referential_demo


class TestSelfReferential:
    def test_manager_and_subordinates_navigation(self) -> None:
        engine = create_engine("sqlite://", echo=False)
        self_referential_demo.Base.metadata.create_all(engine)
        SessionLocal = sessionmaker(bind=engine)

        with SessionLocal() as session:
            ceo = self_referential_demo.Employee(name="대표 김대표")
            manager = self_referential_demo.Employee(name="팀장 이팀장", manager=ceo)
            staff = self_referential_demo.Employee(name="사원 박사원", manager=manager)

            session.add_all([ceo, manager, staff])
            session.commit()

            found_staff = (
                session.query(self_referential_demo.Employee).filter_by(name="사원 박사원").one()
            )
            found_ceo = (
                session.query(self_referential_demo.Employee).filter_by(name="대표 김대표").one()
            )

            assert found_staff.manager.name == "팀장 이팀장"
            assert found_staff.manager.manager.name == "대표 김대표"
            assert [e.name for e in found_ceo.subordinates] == ["팀장 이팀장"]
