"""회원 저장소 인터페이스."""

from abc import ABC, abstractmethod

from ch11.domain.member import Member


class MemberRepository(ABC):
    """회원 저장소 추상 클래스."""

    @abstractmethod
    def save(self, member: Member) -> Member:
        """회원을 저장하고 저장된 회원(ID 포함)을 반환한다."""
        ...

    @abstractmethod
    def find_by_id(self, member_id: int) -> Member | None:
        """ID로 회원을 조회한다."""
        ...

    @abstractmethod
    def find_by_name(self, name: str) -> Member | None:
        """이름으로 회원을 조회한다."""
        ...

    @abstractmethod
    def find_all(self, skip: int = 0, limit: int | None = None) -> list[Member]:
        """회원을 페이징하여 조회한다. limit이 None이면 제한하지 않는다."""
        ...
