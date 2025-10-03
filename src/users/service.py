from http.client import HTTPException

from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from src.users.schemas import UserCreate, UserUpdate
from src.database import get_password_hash
from src.users.models import Users
from sqlalchemy import update
from src.transactions.models import Transactions

class UserService():

    @staticmethod
    async def create(user: UserCreate, session: AsyncSession):
        hashed_password = get_password_hash(user.password)
        db_user = Users(
            name=user.name,
            password=hashed_password,
            email=user.email
        )

        session.add(db_user)
        await session.commit()
        await session.refresh(db_user)
        return db_user

    @staticmethod
    async def update_byid(user_id: int, session: AsyncSession, user: UserUpdate):
        user_db = await session.get(Users, user_id)
        name = user.new_name if user.new_name else user_db.name
        email = user.new_email if user.new_email else user_db.email

        if user.new_password:
            if get_password_hash(user.old_password) != user_db.password:
                raise HTTPException(status_code=401, detail='old password dont equal password in database')

        password = get_password_hash(user.new_password) if user.new_password and get_password_hash(
            user.old_password) == user_db.password else user_db.password

        update_stmt = update(Users).where(Users.id == user_id).values(
            name=name,
            password=password,
            email=email,
            updated_at=datetime.utcnow()
        )
        await session.execute(update_stmt)
        await session.commit()
        await session.refresh(user_db)
        return user_db

    @staticmethod
    async def delete(user, session):
        db_trans = await session.get(Transactions, user.id)
        if db_trans:
            HTTPException(status_code=404, detail="Exist transactions with this user")

        await session.delete(user)
        await session.commit()

        return {"msg": f"Delete user with name {user.name} succes"}