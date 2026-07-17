"""의존성 설정.

저장소 구현체를 중앙에서 결정한다.
ORM 구현체로 교체하려면 get_*_service() 함수 내부만 변경하면 된다.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from ch11.database.connection import get_session
from ch11.repository.orm_member_repository import OrmMemberRepository
from ch11.repository.orm_team_repository import OrmTeamRepository
from ch11.service.member_service import MemberService
from ch11.service.team_service import TeamService

SessionDep = Annotated[Session, Depends(get_session)]


def get_team_service(session: SessionDep) -> TeamService:
    """TeamService 인스턴스를 반환한다."""
    return TeamService(OrmTeamRepository(session))


TeamServiceDep = Annotated[TeamService, Depends(get_team_service)]


def get_member_service(session: SessionDep) -> MemberService:
    """MemberService 인스턴스를 반환한다."""
    return MemberService(OrmMemberRepository(session), OrmTeamRepository(session))


MemberServiceDep = Annotated[MemberService, Depends(get_member_service)]
