from datetime import datetime
from http.client import HTTPException
from sqlalchemy import select, func
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from typing_extensions import Annotated, Optional
from datetime import datetime, timedelta, timezone

from src.database import get_db

from src.verification_email.service import EmailService
from src.verification_email.redis_util import get_redis
from src.verification_email.verification_service import VerificationService
from src.auth.router import get_current_user
from src.users.models import Users
from src.verification_email.schemas import EmailResponse
router = APIRouter(prefix='/verification-email', tags=['ВЕРИФИКАЦИЯ ПОЧТЫ'])

async def get_verification_service() -> VerificationService:
    async with get_redis() as redis_client:
        yield VerificationService(redis_client)

@router.post("/send-code")
async def send_verification_code(
        email: str,
        service_email: Annotated[EmailService, Depends(EmailService)],
        background_tasks: BackgroundTasks,
        service: VerificationService = Depends(get_verification_service),
        session: Session = Depends(get_db)

):
    email = email.upper()
    user_db_stmt = await session.execute(select(Users).where(func.upper(Users.email) == email))
    user_db = user_db_stmt.scalar_one_or_none()
    if user_db is None:
        raise HTTPException(status_code=401, detail="Dont have user with this email")
    code = await service.generate_and_save_code(email)

    background_tasks.add_task(service_email.send_email, email, "Verification code", code)

    return {"message": "Verification code sent"}


@router.post("/verify-email")
async def verify_email(
        code: str,
        email: str,
        service: VerificationService = Depends(get_verification_service),
        session: Session = Depends(get_db)

):
    email = email.upper()
    print(email, code)
    is_valid = await service.verify_code(email, code)
    print(is_valid)
    if not is_valid:
        raise HTTPException(status_code=400, detail="Invalid code")

    user_db = (await session.execute(select(Users).where(func.upper(Users.email) == email))).scalar_one_or_none()
    if user_db is None:
        raise HTTPException(status_code=401, detail="Dont have user with this email")

    user_db.is_active = is_valid
    await session.commit()
    return {"message": "Email verified successfully"}