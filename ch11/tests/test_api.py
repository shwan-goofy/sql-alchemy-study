"""ch11 API 계층(라우터) 전체 흐름 검증: TestClient + 인메모리 SQLite."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from ch11.database.connection import Base, get_session
from ch11.main import app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestSessionLocal = sessionmaker(bind=engine)

    def override_get_session():
        session = TestSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_get_session
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


class TestHealthApi:
    def test_health_check(self, client: TestClient) -> None:
        response = client.get("/health")

        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestTeamApi:
    def test_create_and_get_team(self, client: TestClient) -> None:
        response = client.post("/teams", json={"name": "개발팀"})
        assert response.status_code == 201
        team_id = response.json()["id"]

        response = client.get(f"/teams/{team_id}")
        assert response.status_code == 200
        assert response.json()["name"] == "개발팀"

    def test_get_missing_team_returns_404(self, client: TestClient) -> None:
        response = client.get("/teams/999")

        assert response.status_code == 404
        assert "detail" in response.json()

    def test_find_all_teams_with_paging(self, client: TestClient) -> None:
        for name in ["개발팀", "디자인팀", "인사팀"]:
            client.post("/teams", json={"name": name})

        response = client.get("/teams", params={"skip": 1, "limit": 1})

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["name"] == "디자인팀"


class TestMemberApi:
    def test_join_without_team(self, client: TestClient) -> None:
        response = client.post("/members", json={"name": "김철수"})

        assert response.status_code == 201
        body = response.json()
        assert body["name"] == "김철수"
        assert body["team_id"] is None

    def test_join_with_team(self, client: TestClient) -> None:
        team_id = client.post("/teams", json={"name": "개발팀"}).json()["id"]

        response = client.post("/members", json={"name": "김철수", "team_id": team_id})

        assert response.status_code == 201
        assert response.json()["team_id"] == team_id

    def test_join_with_duplicate_name_returns_409(self, client: TestClient) -> None:
        client.post("/members", json={"name": "김철수"})

        response = client.post("/members", json={"name": "김철수"})

        assert response.status_code == 409
        assert "detail" in response.json()

    def test_join_with_nonexistent_team_returns_404(self, client: TestClient) -> None:
        response = client.post("/members", json={"name": "김철수", "team_id": 999})

        assert response.status_code == 404
        assert "detail" in response.json()

    def test_find_all_and_find_by_id(self, client: TestClient) -> None:
        created = client.post("/members", json={"name": "김철수"}).json()

        list_response = client.get("/members")
        assert list_response.status_code == 200
        assert len(list_response.json()) == 1

        get_response = client.get(f"/members/{created['id']}")
        assert get_response.status_code == 200
        assert get_response.json()["name"] == "김철수"

    def test_get_missing_member_returns_404(self, client: TestClient) -> None:
        response = client.get("/members/999")

        assert response.status_code == 404
        assert "detail" in response.json()

    def test_find_all_members_with_paging(self, client: TestClient) -> None:
        for name in ["김철수", "이영희", "박민수"]:
            client.post("/members", json={"name": name})

        response = client.get("/members", params={"skip": 1, "limit": 1})

        assert response.status_code == 200
        body = response.json()
        assert len(body) == 1
        assert body[0]["name"] == "이영희"
