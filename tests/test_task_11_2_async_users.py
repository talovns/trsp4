import pytest
import pytest_asyncio
from faker import Faker
from httpx import ASGITransport, AsyncClient

from my_project.main import app, reset_state

pytestmark = pytest.mark.asyncio


@pytest.fixture(autouse=True)
def clean_state():
    reset_state()
    yield
    reset_state()


@pytest.fixture
def fake():
    Faker.seed(12345)
    return Faker("ru_RU")


@pytest.fixture
def user_payload(fake):
    return {
        "username": fake.user_name(),
        "age": fake.random_int(min=19, max=80),
    }


@pytest_asyncio.fixture
async def async_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client


class TestUsersApiAsync:
    async def test_create_user_returns_201_and_response_structure(self, async_client, user_payload):
        response = await async_client.post("/users", json=user_payload)

        assert response.status_code == 201
        data = response.json()
        assert set(data) == {"id", "username", "age"}
        assert isinstance(data["id"], int)
        assert data["username"] == user_payload["username"]
        assert data["age"] == user_payload["age"]

    async def test_get_existing_user_returns_200(self, async_client, user_payload):
        created = await async_client.post("/users", json=user_payload)
        user_id = created.json()["id"]

        response = await async_client.get(f"/users/{user_id}")

        assert response.status_code == 200
        assert response.json() == {"id": user_id, **user_payload}

    async def test_get_missing_user_returns_404(self, async_client):
        response = await async_client.get("/users/999")

        assert response.status_code == 404
        assert response.json() == {"detail": "User not found"}

    async def test_delete_existing_user_returns_204(self, async_client, user_payload):
        created = await async_client.post("/users", json=user_payload)
        user_id = created.json()["id"]

        response = await async_client.delete(f"/users/{user_id}")

        assert response.status_code == 204
        assert response.content == b""

    async def test_delete_same_user_twice_returns_404(self, async_client, user_payload):
        created = await async_client.post("/users", json=user_payload)
        user_id = created.json()["id"]

        first_delete = await async_client.delete(f"/users/{user_id}")
        second_delete = await async_client.delete(f"/users/{user_id}")

        assert first_delete.status_code == 204
        assert second_delete.status_code == 404
        assert second_delete.json() == {"detail": "User not found"}

    @pytest.mark.parametrize("age", [0, 1, 18, 130])
    async def test_boundary_valid_age_values(self, async_client, fake, age):
        payload = {"username": fake.user_name(), "age": age}

        response = await async_client.post("/users", json=payload)

        assert response.status_code == 201
        assert response.json()["age"] == age

    @pytest.mark.parametrize("age", [-1, 131])
    async def test_invalid_age_boundaries_return_422(self, async_client, fake, age):
        payload = {"username": fake.user_name(), "age": age}

        response = await async_client.post("/users", json=payload)

        assert response.status_code == 422
