"""자주 쓰는 패턴: 자기참조 관계(self-referential relationship) - Employee 조직도."""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Employee(Base):
    """같은 테이블(Employee)이 스스로를 참조한다: 직원 <-> 상사."""

    __tablename__ = "employee"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    manager_id: Mapped[int | None] = mapped_column(ForeignKey("employee.id"))

    # remote_side: "FK가 가리키는 반대편(부모 쪽)"이 어디인지 명시해야 한다.
    # 자기참조에서는 "다(N)"와 "일(1)"이 같은 테이블이라 SQLAlchemy가
    # 방향을 스스로 판단하지 못하므로, remote_side=[id]로 "id가 있는 쪽이 상위(부모)"라고 알려준다.
    manager: Mapped["Employee | None"] = relationship(
        back_populates="subordinates", remote_side="Employee.id"
    )
    subordinates: Mapped[list["Employee"]] = relationship(back_populates="manager")


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        ceo = Employee(name="대표 김대표")
        manager = Employee(name="팀장 이팀장", manager=ceo)
        staff = Employee(name="사원 박사원", manager=manager)

        session.add_all([ceo, manager, staff])
        session.commit()

        found_staff = session.query(Employee).filter_by(name="사원 박사원").one()
        print("사원의 상사:", found_staff.manager.name)
        print("상사의 상사:", found_staff.manager.manager.name)

        found_ceo = session.query(Employee).filter_by(name="대표 김대표").one()
        print("대표의 직속 부하:", [e.name for e in found_ceo.subordinates])


if __name__ == "__main__":
    run_demo()
