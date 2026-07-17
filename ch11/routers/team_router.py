"""팀 라우터."""

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, Field

from ch11.config import TeamServiceDep

router = APIRouter(prefix="/teams", tags=["teams"])


class TeamCreate(BaseModel):
    """팀 생성 요청 스키마."""

    name: str = Field(..., min_length=1, description="팀 이름")


class TeamResponse(BaseModel):
    """팀 응답 스키마."""

    id: int
    name: str


@router.post("", response_model=TeamResponse, status_code=status.HTTP_201_CREATED, summary="팀 생성")
def create_team(request: TeamCreate, service: TeamServiceDep) -> TeamResponse:
    """새 팀을 생성한다."""
    team = service.create_team(request.name)
    return TeamResponse(id=team.id, name=team.name)


@router.get("", response_model=list[TeamResponse], summary="팀 목록 조회 (페이징)")
def find_all(
    service: TeamServiceDep,
    skip: int = Query(default=0, ge=0, description="건너뛸 팀 수"),
    limit: int | None = Query(default=None, ge=1, le=100, description="가져올 최대 팀 수"),
) -> list[TeamResponse]:
    """팀 목록을 `skip`/`limit` 쿼리 파라미터로 페이징하여 반환한다."""
    teams = service.find_all_teams(skip=skip, limit=limit)
    return [TeamResponse(id=t.id, name=t.name) for t in teams]


@router.get(
    "/{team_id}",
    response_model=TeamResponse,
    summary="팀 단건 조회",
    responses={404: {"description": "팀을 찾을 수 없음"}},
)
def find_team(team_id: int, service: TeamServiceDep) -> TeamResponse:
    """ID로 특정 팀을 조회한다.

    `TeamNotFoundError`는 전역 예외 핸들러가 404 JSON 응답으로 변환한다.
    """
    team = service.find_team(team_id)
    return TeamResponse(id=team.id, name=team.name)
