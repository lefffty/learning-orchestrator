import logging
from decimal import Decimal

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import (DatabaseDependency, RequireAdmin,
                                  RequireApplicationAccess, RequireAuth)
from app.repositories.application import ApplicationRepository
from app.repositories.course import CourseRepository
from app.repositories.role import RoleRepository
from app.repositories.user import UserRepository
from app.schemas.application import (ApplicationAssignTeacher,
                                     ApplicationCreate, ApplicationResponse,
                                     ApplicationUpdate, ApplicationVerify)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get(
    "/",
    response_model=list[ApplicationResponse],
    status_code=status.HTTP_200_OK,
)
async def get_applications(
    db: DatabaseDependency,
    requester_id: RequireAuth,
    skip: int = 0,
    limit: int = 100,
    verified: bool | None = None,
):
    from app.api.dependencies import \
        _is_admin  # локальный импорт, чтобы не плодить циклические
    is_admin = await _is_admin(requester_id, db)

    repo = ApplicationRepository(db)
    applications = await repo.get_all(
        skip=skip,
        limit=limit,
        requester_id=requester_id,
        is_admin=is_admin,
        verified=verified,
    )
    logger.info(
        "Пользователь id=%d запросил список заявок (admin=%s)",
        requester_id, is_admin, extra={"user_id": requester_id},
    )
    return applications


@router.get(
    "/{application_id}",
    response_model=ApplicationResponse,
    status_code=status.HTTP_200_OK,
)
async def get_application(
    application: RequireApplicationAccess,
    requester_id: RequireAuth,
):
    return application


@router.post(
    "/",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_application(
    data: ApplicationCreate,
    db: DatabaseDependency,
    requester_id: RequireAuth,
):
    course = await CourseRepository(db).get_by_id(data.course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Курс не найден",
        )

    repo = ApplicationRepository(db)
    application = await repo.create(
        student_id=requester_id,
        course_id=data.course_id,
        agreed_price=Decimal(course.price),
        agreed_lesson_count=course.lesson_count,
    )
    logger.info(
        "Пользователь id=%d создал заявку id=%d на курс id=%d",
        requester_id, application.application_id, data.course_id,
        extra={"user_id": requester_id},
    )
    return application


@router.patch(
    "/{application_id}",
    response_model=ApplicationResponse,
    status_code=status.HTTP_200_OK,
)
async def update_application(
    application_id: int,
    data: ApplicationUpdate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = ApplicationRepository(db)

    existing = await repo.get_by_id(application_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заявка не найдена",
        )

    if existing.verified:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя изменить подтверждённую заявку",
        )

    if data.course_id is not None:
        course = await CourseRepository(db).get_by_id(data.course_id)
        if course is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Курс не найден",
            )

    updated = await repo.update(application_id, data)
    logger.info(
        "Админ id=%d обновил заявку id=%d", requester_id, application_id,
        extra={"user_id": requester_id},
    )
    return updated


@router.patch(
    "/{application_id}/verify",
    response_model=ApplicationResponse,
    status_code=status.HTTP_200_OK,
)
async def verify_application(
    application_id: int,
    data: ApplicationVerify,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = ApplicationRepository(db)

    existing = await repo.get_by_id(application_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заявка не найдена",
        )
    if existing.verified:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Заявка уже подтверждена",
        )

    updated = await repo.verify(
        application_id=application_id,
        admin_id=requester_id,
        agreed_price=data.agreed_price,
        agreed_lesson_count=data.agreed_lesson_count,
    )
    logger.info(
        "Админ id=%d подтвердил заявку id=%d", requester_id, application_id,
        extra={"user_id": requester_id},
    )
    return updated


@router.patch(
    "/{application_id}/assign-teacher",
    response_model=ApplicationResponse,
    status_code=status.HTTP_200_OK,
)
async def assign_teacher(
    application_id: int,
    data: ApplicationAssignTeacher,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = ApplicationRepository(db)

    existing = await repo.get_by_id(application_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заявка не найдена",
        )

    user_repo = UserRepository(db)
    teacher = await user_repo.get_by_id(data.teacher_id)
    if teacher is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Преподаватель не найден",
        )

    teacher_role = await RoleRepository(db).get_by_name("teacher")
    if teacher_role is None or not await user_repo.has_role(
        data.teacher_id, teacher_role.role_id
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Пользователь не имеет роли преподавателя",
        )

    updated = await repo.assign_teacher(application_id, data.teacher_id)
    logger.info(
        "Админ id=%d назначил преподавателя id=%d на заявку id=%d",
        requester_id, data.teacher_id, application_id,
        extra={"user_id": requester_id},
    )
    return updated


@router.delete(
    "/{application_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_application(
    application_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = ApplicationRepository(db)

    existing = await repo.get_by_id(application_id)
    if existing is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заявка не найдена",
        )

    await repo.delete(application_id)
    logger.info(
        "Админ id=%d удалил заявку id=%d", requester_id, application_id,
        extra={"user_id": requester_id},
    )
    return None
