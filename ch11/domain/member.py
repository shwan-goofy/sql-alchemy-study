"""회원 도메인 모델."""

from pydantic import BaseModel, Field


class Member(BaseModel):
    """회원 도메인 모델.

    Attributes:
        id: 회원 고유 식별자. 저장소에서 자동 할당된다.
        name: 회원 이름. 공백일 수 없다.
        team_id: 소속 팀 ID. 아직 팀에 속하지 않으면 None이다.
    """

    id: int | None = Field(default=None, description="회원 고유 ID")
    name: str = Field(..., min_length=1, description="회원 이름")
    team_id: int | None = Field(default=None, description="소속 팀 ID")
