"""4.1 Declarative vs Imperative 매핑 비교."""

from sqlalchemy import Column, Integer, String, Table, create_engine
from sqlalchemy.orm import Session, registry


def build_imperative_member_class() -> tuple[type, "registry"]:
    mapper_registry = registry()

    member_table = Table(
        "member",
        mapper_registry.metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(50)),
    )

    class Member:
        def __init__(self, name: str):
            self.name = name

        def __repr__(self) -> str:
            return f"Member(id={getattr(self, 'id', None)!r}, name={self.name!r})"

    mapper_registry.map_imperatively(Member, member_table)
    return Member, mapper_registry


def run_demo() -> None:
    Member, mapper_registry = build_imperative_member_class()

    engine = create_engine("sqlite://", echo=False)
    mapper_registry.metadata.create_all(engine)

    with Session(engine) as session:
        session.add(Member(name="김철수"))
        session.commit()

        member = session.query(Member).first()
        print("Imperative 매핑으로 조회한 회원:", member)


if __name__ == "__main__":
    run_demo()
