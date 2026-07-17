"""5장 정리: 실무에서 자주 쓰는 relationship 패턴 두 가지.

1. order_by: 컬렉션을 항상 정렬된 순서로 로딩한다.
2. @property: relationship 컬렉션을 활용한 읽기 전용 편의 속성을 만든다.
"""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker


class Base(DeclarativeBase):
    pass


class Team(Base):
    __tablename__ = "team"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))

    # order_by: team.members를 조회할 때마다 name 오름차순으로 정렬된 결과를 준다.
    members: Mapped[list["Member"]] = relationship(back_populates="team", order_by="Member.name")

    @property
    def member_count(self) -> int:
        """relationship 컬렉션을 그대로 활용하는 읽기 전용 편의 속성."""
        return len(self.members)


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    team_id: Mapped[int | None] = mapped_column(ForeignKey("team.id"), nullable=True)

    team: Mapped["Team | None"] = relationship(back_populates="members")


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        team = Team(name="개발팀")
        # 일부러 이름 역순으로 추가해도, order_by 덕분에 조회 시 항상 정렬되어 나온다.
        team.members.append(Member(name="박영희"))
        team.members.append(Member(name="김철수"))
        team.members.append(Member(name="이민수"))

        session.add(team)
        session.commit()

        team = session.query(Team).filter_by(name="개발팀").one()
        print("정렬된 팀원 이름:", [member.name for member in team.members])
        print("team.member_count:", team.member_count)


if __name__ == "__main__":
    run_demo()
