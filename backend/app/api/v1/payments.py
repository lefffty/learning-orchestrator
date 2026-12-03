import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import DatabaseDependency, RequireAdmin, RequireAuth
from app.repositories.application import ApplicationRepository
from app.repositories.payment import PaymentRepository
from app.schemas.payment import PaymentCreate, PaymentResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/payments", tags=["payments"])


@router.get(
    "/",
    response_model=list[PaymentResponse],
    status_code=status.HTTP_200_OK,
)
async def get_payments(
    db: DatabaseDependency,
    requester_id: RequireAuth,
    skip: int = 0,
    limit: int = 100,
):
    from app.api.dependencies import _is_admin
    is_admin = await _is_admin(requester_id, db)

    repo = PaymentRepository(db)
    payments = await repo.get_all(
        skip=skip, limit=limit, requester_id=requester_id, is_admin=is_admin
    )
    return payments


@router.post(
    "/",
    response_model=PaymentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_payment(
    data: PaymentCreate,
    db: DatabaseDependency,
    requester_id: RequireAuth,
):
    app_repo = ApplicationRepository(db)
    application = await app_repo.get_by_id(data.application_id)
    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заявка не найдена",
        )

    if application.student_id != requester_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Вы можете оплатить только свою заявку",
        )

    if not application.verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя оплатить неподтвержденную заявку",
        )

    repo = PaymentRepository(db)
    payment = await repo.create(
        application_id=data.application_id,
        amount=data.amount,
    )
    
    logger.info(
        "Студент id=%d создал платеж id=%d для заявки id=%d",
        requester_id, payment.payment_id, data.application_id,
        extra={"user_id": requester_id},
    )
    return payment


@router.patch(
    "/{payment_id}/confirm",
    response_model=PaymentResponse,
    status_code=status.HTTP_200_OK,
)
async def confirm_payment(
    payment_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = PaymentRepository(db)
    payment = await repo.get_by_id(payment_id)
    
    if payment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Платеж не найден",
        )

    if payment.status == "confirmed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Платеж уже подтвержден",
        )

    updated_payment = await repo.confirm(payment_id)
    
    logger.info(
        "Админ id=%d подтвердил платеж id=%d", 
        requester_id, payment_id,
        extra={"user_id": requester_id},
    )
    return updated_payment
