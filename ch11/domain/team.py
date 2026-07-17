"""팀 도메인 모델."""

from pydantic import BaseModel, Field


class Team(BaseModel):
    """팀 도메인 모델.

    Attributes:
        id: 팀 고유 식별자. 저장소에서 자동 할당된다.
        name: 팀 이름. 공백일 수 없다.
    """

    id: int | None = Field(default=None, description="팀 고유 ID")
    name: str = Field(..., min_length=1, description="팀 이름")
