"""Ch11. 웹 애플리케이션 제작 - FastAPI + SQLAlchemy Repository 패턴

도메인(Pydantic)과 ORM 엔티티(SQLAlchemy)를 분리하고,
Repository 패턴으로 서비스 계층이 SQLAlchemy를 직접 알지 못하게 구성한다.

실행 방법:
    uv run uvicorn ch11.main:app --reload
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from ch11.database.connection import create_tables
from ch11.routers import member_router, team_router
from ch11.service.errors import DomainError


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """FastAPI 앱의 시작/종료 이벤트를 처리한다.

    앱 시작 시 DB 테이블을 자동으로 생성한다.
    """
    create_tables()
    yield


app = FastAPI(
    title="SQLAlchemy 수업 - Ch11",
    description="FastAPI + SQLAlchemy Repository 패턴 예제",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(team_router.router)
app.include_router(member_router.router)


@app.exception_handler(DomainError)
async def handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
    """도메인 예외를 일관된 JSON 에러 응답으로 변환한다.

    라우터마다 `try/except`를 반복하지 않고, 서비스가 던진 예외
    (`DuplicateNameError`, `MemberNotFoundError` 등)를 이 한 곳에서
    `{"detail": "..."}` 형태의 응답과 알맞은 상태 코드로 바꿔준다.
    """
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})


@app.get("/health", tags=["health"], summary="헬스체크")
def health() -> dict[str, str]:
    """서버가 살아 있는지 확인하는 엔드포인트. 배포/모니터링 도구가 주기적으로 호출한다."""
    return {"status": "ok"}
