from typing_extensions import Annotated
from fastapi import APIRouter, Depends
from src.database import get_db

from src.auth.router import get_current_active_user
from src.transactions.service import *

router = APIRouter(prefix='/transaction', tags=['ТРАНЗАКЦИИ'])

@router.post("/create/") #, response_model=TransactionResponse
async def create_transaction(current_user: Annotated[Users, Depends(get_current_active_user)],
                             transaction: TransactionCreate,
                             session: AsyncSession = Depends(get_db)):

    return TransactionService.create(current_user, session, transaction)

@router.get("/user_transactions/", response_model=UserTransactions)
async def get_all_user_transactions(current_user: Annotated[Users, Depends(get_current_active_user)], session: AsyncSession = Depends(get_db)):

    return UserTransactions.model_validate(TransactionService.user_transactions(current_user, session))

@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_one_transaction(current_user: Annotated[Users, Depends(get_current_active_user)], transaction_id: int, session: AsyncSession = Depends(get_db)):
    db_trans = TransactionService.user_transaction(current_user, session, transaction_id)
    return db_trans

@router.put("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction(current_user: Annotated[Users, Depends(get_current_active_user)], transaction_id: int, transaction: TransactionUpdate, session: AsyncSession = Depends(get_db)):
    db_trans = TransactionService.update_byid(current_user, session, transaction_id, transaction)
    return db_trans

@router.delete("/{transaction_id}")
async def delete_transaction(current_user: Annotated[Users, Depends(get_current_active_user)],transaction_id: int, session: AsyncSession = Depends(get_db)):
    TransactionService.delete_byid(current_user, session, transaction_id)
    return {"msg":f"Delete transaction with id {transaction_id} succes"}