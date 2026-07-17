# SQLAlchemy ORM 수업 자료

Python 3.11.9 기반 SQLAlchemy 2.0 ORM 입문 수업 자료다.
"자바 ORM 표준 JPA 프로그래밍"(김영한) 강의와 동일한 흐름·예제 도메인(회원-팀, 주문-상품)으로 구성했다.
ORM을 처음 접하는 사람도 따라올 수 있도록 개념 설명 → 그림/비유 → 예제 코드 → 실행 결과 순으로 각 챕터를 전개한다.

## 대상

- Python 기초 문법은 알지만 ORM은 처음인 백엔드 입문자
- SQL은 다룰 줄 알지만 "왜 ORM을 쓰는가"가 궁금한 개발자

## 학습 목표

- SQL 중심 개발의 문제점과 ORM이 해결하는 문제를 이해한다
- SQLAlchemy의 Engine, Session, Identity Map 등 핵심 동작 원리를 이해한다
- 다양한 연관관계(1:N, N:1, 1:1, N:M)를 상황에 맞게 매핑한다
- 지연 로딩, N+1 문제, cascade 등 실무에서 자주 겪는 이슈를 다룬다
- SQLAlchemy 2.0 스타일 쿼리(Core/ORM)로 원하는 데이터를 조회한다
- FastAPI + Repository 패턴으로 실제 웹 애플리케이션에 적용한다

## 환경

- Python 3.11.9
- 패키지 관리: uv
- DB: SQLite (별도 설치 없이 즉시 실행 가능)

## 예제 도메인

5장부터는 아래 도메인을 챕터가 진행될수록 확장해가며 재사용한다. (JPA 책과 동일한 도메인)

- `Member` (회원) - `Team` (팀): 다대일/일대다
- `Order` (주문) - `Member`, `Delivery`(일대일), `OrderItem`(일대다)
- `Item` (상품, 상속 매핑) - `Book`/`Album`/`Movie`
- `Category` (카테고리) - `Item`: 다대다

## 챕터 구성

| 챕터 | 제목 | 내용 |
|------|------|------|
| Ch01 | ORM과 문제점 | SQL 반복 문제, 패러다임 불일치, SQLAlchemy Core vs ORM |
| Ch02 | SQLAlchemy 시작 | 설치, Engine, Declarative Base, Session, 트랜잭션 |
| Ch03 | Session과 Identity Map | 객체 생명주기, flush, merge, detach |
| Ch04 | 매핑(Mapping) | Table/Column 매핑, 스키마 생성, PK 전략, 컬럼 타입 |
| Ch05 | 연관관계 매핑 기초 | FK, relationship(), back_populates, 연관관계의 주인 |
| Ch06 | 다양한 연관관계 매핑 | 다대일/일대다, 일대일, 다대다 |
| Ch07 | 고급 매핑 | 상속 매핑, Mixin, 복합 기본키 |
| Ch08 | 지연 로딩과 연관관계 관리 | Lazy Loading, N+1, cascade, delete-orphan |
| Ch09 | 값 타입 | Composite 타입, 불변 객체, 값 비교 |
| Ch10 | 쿼리 언어 | Core, ORM 2.0 스타일, 조인, 서브쿼리, 벌크 연산 |
| Ch11 | 웹 애플리케이션 제작 | FastAPI 연동, Repository 패턴 |

## 실행 방법

```bash
# 의존성 설치
uv sync

# 챕터별 예제 전체 실행 (예: ch05) - 해당 챕터의 모든 데모를 순서대로 실행한다
uv run python -m ch05.main

# 챕터 내 특정 데모 파일만 실행 (예: ch05의 1단계 예제)
uv run python -m ch05.step1_fk_only

# 챕터별 테스트 실행 (예: ch05)
uv run pytest ch05/tests/

# 전체 테스트 실행
uv run pytest
```

Ch01~Ch10은 각 챕터 패키지에 `main.py`가 있어 `uv run python -m chNN.main` 한 번으로 해당 챕터의 모든 데모를 순서대로 실행할 수 있다.
Ch11은 데모 스크립트가 아니라 FastAPI 웹 애플리케이션이므로 실행 방법이 다르다.

```bash
# Ch11: FastAPI 서버 실행
uv run uvicorn ch11.main:app --reload
```

## 수업 자료

각 챕터별 개념 설명과 그림/비유는 `docs/` 디렉토리에서 확인할 수 있다. (`docs/ch01.md` ~ `docs/ch11.md`)
