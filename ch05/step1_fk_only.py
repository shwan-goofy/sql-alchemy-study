"""5.1 relationship() 없이 외래 키 컬럼만 매핑했을 때의 불편함."""

from sqlalchemy import ForeignKey, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class Team(Base):
    __tablename__ = "team"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))


class Member(Base):
    __tablename__ = "member"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    team_id: Mapped[int] = mapped_column(ForeignKey("team.id"))


def run_demo() -> None:
    engine = create_engine("sqlite://", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    with SessionLocal() as session:
        team = Team(name="개발팀")
        session.add(team)
        session.flush()
        session.add(Member(name="김철수", team_id=team.id))
        session.commit()

        member = session.query(Member).filter_by(name="김철수").one()
        print("member.team_id:", member.team_id)  # 숫자만 있을 뿐, 팀 객체가 아니다

        # 팀 이름을 알려면 team_id로 재조회해야 한다.
        team_again = session.get(Team, member.team_id)
        print("재조회한 팀 이름:", team_again.name)


if __name__ == "__main__":
    run_demo()
