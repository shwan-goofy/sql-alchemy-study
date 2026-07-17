"""서비스 계층 공통 예외.

라우터마다 `try/except HTTPException` 코드를 반복해서 쓰지 않도록,
모든 도메인 예외가 이 기반 클래스를 상속하게 한다.
`ch11/main.py`의 전역 예외 핸들러가 `DomainError`를 가로채서
`status_code`에 맞는 JSON 에러 응답으로 일괄 변환한다.
"""


class DomainError(Exception):
    """모든 도메인(서비스) 예외의 공통 기반 클래스."""

    status_code: int = 500


class NotFoundError(DomainError):
    """요청한 리소스가 존재하지 않을 때 사용한다."""

    status_code = 404


class ConflictError(DomainError):
    """리소스 상태 충돌(중복 등)이 발생했을 때 사용한다."""

    status_code = 409
