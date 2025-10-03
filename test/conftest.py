from os import access

import pytest
from httpx import ASGITransport, AsyncClient
from src.main import app
from src.database import POSTGRES_DB

# @pytest.fixture(scope="session", autouse=True)
# def test_setup_db():
#     print('i am here in database test')
#     print(f"{POSTGRES_DB=}")

@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"

@pytest.fixture(scope="function")
async def test_auth_default_user():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.post("/auth/token", data={'username': 'michel', 'password': '1234'})

    print(response.json())
    token = response.json()
    assert response.status_code == 200
    print(token['access_token'])
    yield token