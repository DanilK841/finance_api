from sqlalchemy.ext.asyncio import AsyncSession

from src.transaction_types.models import TransactionTypes
from src.transactions.models import Transactions
from http.client import HTTPException
from sqlalchemy import select, update
from src.transactions.schemas import TransactionResponse, TransactionCreate, UserTransactions, TransactionUpdate
from src.users.models import Users
from sqlalchemy.orm import selectinload


class TransactionService():

    @staticmethod
    async def create(user, session: AsyncSession, transaction: TransactionCreate):
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        trans_type = await session.get(TransactionTypes, transaction.type_id)
        if not trans_type:
            raise HTTPException(status_code=404, detail="Type transactions not found")

        db_trans: Transactions = Transactions(**transaction.dict())
        db_trans.user_id = user.id
        session.add(db_trans)
        await session.commit()
        await session.refresh(db_trans)
        return db_trans

    @staticmethod
    async def user_transactions(user, session):
        db_user_transactions_stmt = await session.execute(select(Users)
                                                          .where(Users.id == user.id)
                                                          .options(
            selectinload(Users.transactions)  # Загружаем транзакции
            .selectinload(Transactions.transaction_types)  # И их типы
            )
                                                          )
        db_user_transactions = db_user_transactions_stmt.unique().scalar_one_or_none()
        if not db_user_transactions:
            raise HTTPException(status_code=404, detail="User not found")
        return db_user_transactions

    @staticmethod
    async def user_transaction(user, session, transaction_id: int):
        result = await session.execute(select(Transactions).where(Transactions.id == transaction_id).options(
            selectinload(Transactions.transaction_types)))
        db_trans = result.scalar_one_or_none()
        if db_trans.user_id != user.id:
            raise HTTPException(status_code=401, detail="This transactions belong to another user")
        return db_trans

    @staticmethod
    async def update_byid(user, session, transaction_id: int, transaction: TransactionUpdate):
        db_trans = await session.get(Transactions, transaction_id)
        if db_trans.user_id != user.id:
            raise HTTPException(status_code=401, detail="This transactions belong to another user")
        amount = transaction.amount if transaction.amount else db_trans.amount
        if amount < 0:
            raise HTTPException(status_code=404, detail="Amount must be greater than 0")
        category = transaction.category if transaction.category else db_trans.category
        status = transaction.status if transaction.status else db_trans.status
        type_id = transaction.type_id if transaction.type_id else db_trans.type_id
        trans_type = await session.get(TransactionTypes, type_id)
        if not trans_type:
            raise HTTPException(status_code=404, detail="Type transactions not found")

        update_stmt = update(Transactions).where(Transactions.id == transaction_id).values(
            amount=amount,
            category=category,
            status=status,
            type_id=type_id
        )
        await session.execute(update_stmt)
        await session.commit()
        await session.refresh(db_trans)
        return db_trans

    @staticmethod
    async def delete_byid(user, session, transaction_id: int):
        db_trans = await session.get(Transactions, transaction_id)
        if db_trans.user_id != user.id:
            raise HTTPException(status_code=401, detail="This transactions belong to another user")
        await session.delete(db_trans)
        await session.commit()
