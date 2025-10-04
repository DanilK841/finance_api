from sqlalchemy import select
from fastapi import APIRouter, Depends

from typing_extensions import Annotated

from src.database import get_db

from src.users.schemas import UserResponse
from src.auth.router import get_current_active_user
from src.users.service import *

router = APIRouter(prefix='/user', tags=['ПОЛЬЗОВАТЕЛИ'])
# tags - for documentation
# prefix - for url


@router.post("/", response_model=UserResponse)
async def create_user(user: UserCreate, session: AsyncSession = Depends(get_db)):
    db_user = UserService.create(user, session)
    return db_user

@router.put("/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user: UserUpdate, session: AsyncSession = Depends(get_db)):

    user_db = UserService.update_byid(user_id, session, user)
    return user_db

@router.get("/", response_model=UserResponse)
async def get_user(current_user: Annotated[Users, Depends(get_current_active_user)]):
    return current_user

@router.get("/for_test", response_model=UserResponse)
async def get_default_user():
    user = {'id':7,'name':'Hello','email':'test@mail.ru', 'is_active':False}
    return user


@router.get("/all", response_model=list[UserResponse])
async def get_all_user(session: AsyncSession = Depends(get_db)):
    users_db = await session.execute(select(Users))
    users = users_db.scalars().all()
    return users



# @router.delete("/")
# async def delete_user(current_user: Annotated[Users,Depends(get_current_active_user)], session: AsyncSession = Depends(get_db)):
#     return UserService.delete(current_user, session)
