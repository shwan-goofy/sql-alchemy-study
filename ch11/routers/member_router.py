"""회원 라우터."""

from fastapi import APIRouter, Query, status
from pydantic import BaseModel, Field

from ch11.config import MemberServiceDep

router = APIRouter(prefix="/members", tags=["members"])


class MemberCreate(BaseModel):
    """회원 생성 요청 스키마."""

    name: str = Field(..., min_length=1, description="회원 이름")
    team_id: int | None = Field(default=None, description="소속 팀 ID")


class MemberResponse(BaseModel):
    """회원 응답 스키마."""

    id: int
    name: str
    team_id: int | None


@router.post(
    "",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="회원 가입",
    responses={409: {"description": "이미 존재하는 회원 이름"}, 404: {"description": "팀을 찾을 수 없음"}},
)
def join(request: MemberCreate, service: MemberServiceDep) -> MemberResponse:
    """새 회원을 등록한다.

    `DuplicateNameError`/`TeamNotFoundError`가 발생하면 `ch11/main.py`의
    전역 예외 핸들러(`handle_domain_error`)가 409/404 JSON 응답으로 자동 변환한다.
    라우터는 예외를 잡을 필요 없이 서비스만 호출하면 된다.
    """
    member = service.join(request.name, request.team_id)
    return MemberResponse(id=member.id, name=member.name, team_id=member.team_id)


@router.get("", response_model=list[MemberResponse], summary="회원 목록 조회 (페이징)")
def find_all(
    service: MemberServiceDep,
    skip: int = Query(default=0, ge=0, description="건너뛸 회원 수"),
    limit: int | None = Query(default=None, ge=1, le=100, description="가져올 최대 회원 수"),
) -> list[MemberResponse]:
    """회원 목록을 `skip`/`limit` 쿼리 파라미터로 페이징하여 반환한다.

    예: `GET /members?skip=20&limit=10` -> 21번째~30번째 회원.
    """
    members = service.find_all_members(skip=skip, limit=limit)
    return [MemberResponse(id=m.id, name=m.name, team_id=m.team_id) for m in members]


@router.get(
    "/{member_id}",
    response_model=MemberResponse,
    summary="회원 단건 조회",
    responses={404: {"description": "회원을 찾을 수 없음"}},
)
def find_member(member_id: int, service: MemberServiceDep) -> MemberResponse:
    """ID로 특정 회원을 조회한다.

    `MemberNotFoundError`는 전역 예외 핸들러가 404 JSON 응답으로 변환한다.
    """
    member = service.find_member(member_id)
    return MemberResponse(id=member.id, name=member.name, team_id=member.team_id)
