import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch, AsyncMock

from backend.main import app
from backend.database import get_db, Base
from backend.models import User
from backend.auth import get_password_hash

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module")
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def test_user(setup_database):
    db = TestingSessionLocal()
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=get_password_hash("testpassword"),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    db.delete(user)
    db.commit()
    db.close()


@pytest.fixture
def auth_headers(client, test_user):
    response = client.post(
        "/auth/login", data={"username": "testuser", "password": "testpassword"}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


class TestAuth:
    def test_register_user(self, client):
        response = client.post(
            "/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "newpassword",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"

    def test_register_duplicate_username(self, client, test_user):
        response = client.post(
            "/auth/register",
            json={
                "username": "testuser",
                "email": "another@example.com",
                "password": "password",
            },
        )
        assert response.status_code == 400

    def test_login_success(self, client, test_user):
        response = client.post(
            "/auth/login", data={"username": "testuser", "password": "testpassword"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_credentials(self, client):
        response = client.post(
            "/auth/login", data={"username": "testuser", "password": "wrongpassword"}
        )
        assert response.status_code == 401


class TestStatus:
    def test_status_endpoint(self, client):
        response = client.get("/status")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "database_connected" in data


class TestImport:
    @patch("backend.coingecko_service.CoinGeckoService.get_crypto_data")
    def test_import_data_success(self, mock_get_data, client, auth_headers):
        mock_data = [
            {
                "id": "bitcoin",
                "symbol": "btc",
                "name": "Bitcoin",
                "current_price": 50000,
                "market_cap": 1000000000,
                "total_volume": 100000000,
                "price_change_percentage_24h": 5.0,
                "market_cap_rank": 1,
                "image": "https://example.com/bitcoin.png",
            }
        ]
        mock_get_data.return_value = asyncio.run(AsyncMock(return_value=mock_data)())

        response = client.post("/importar?page=1&per_page=100", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["records_imported"] == 1

    def test_import_data_unauthorized(self, client):
        response = client.post("/importar")
        assert response.status_code == 401


class TestIndicators:
    def test_indicators_unauthorized(self, client):
        response = client.get("/indicadores")
        assert response.status_code == 401

    def test_indicators_authorized(self, client, auth_headers):
        response = client.get("/indicadores", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_cryptocurrencies" in data
        assert "total_market_cap" in data
        assert "average_price_change_24h" in data


class TestCryptos:
    def test_cryptos_unauthorized(self, client):
        response = client.get("/cryptos")
        assert response.status_code == 401

    def test_cryptos_authorized(self, client, auth_headers):
        response = client.get("/cryptos", headers=auth_headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_cryptos_with_filters(self, client, auth_headers):
        response = client.get("/cryptos?symbol=BTC&limit=10", headers=auth_headers)
        assert response.status_code == 200
        assert isinstance(response.json(), list)


if __name__ == "__main__":
    pytest.main([__file__])


