import pytest
from httpx import ASGITransport, AsyncClient
from src.main import app


@pytest.mark.anyio
async def test_get_default_user():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.get("/user/for_test")
    assert response.status_code == 200

@pytest.mark.anyio
async def test_create_user():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.post("/user/", json={"name": "michel", "password":"1234","email":"kolm-danil@mail.ru"})

    print(response.json())
    assert response.status_code == 200

# todo добавить проверки неуспешные сценарии регистрации

@pytest.mark.anyio
async def test_get_user(test_auth_default_user):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        response = await ac.get("/user/", headers={"Authorization": f"Bearer {test_auth_default_user['access_token']}"})

    print(response.json())
    assert response.status_code == 200

# todo нужно добавить отправку email и верификацию
# @pytest.mark.anyio
# async def test_delete_user(test_auth_default_user):
#     async with AsyncClient(
#         transport=ASGITransport(app=app), base_url="http://test"
#     ) as ac:
#         response = await ac.delete("/user/", headers={"Authorization": f"Bearer {test_auth_default_user['access_token']}"})
#
#
#     print(response.json())
#     assert response.status_code == 200