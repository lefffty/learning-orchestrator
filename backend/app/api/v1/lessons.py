import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import DatabaseDependency, RequireAuth
from app.repositories.application import ApplicationRepository
from app.repositories.lesson import LessonRepository
from app.schemas.lesson import LessonComplete, LessonCreate, LessonResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/lessons", tags=["lessons"])


@router.get(
    "/",
    response_model=list[LessonResponse],
    status_code=status.HTTP_200_OK,
)
async def get_lessons(
    db: DatabaseDependency,
    requester_id: RequireAuth,
    skip: int = 0,
    limit: int = 100,
):
    from app.api.dependencies import _is_admin
    is_admin = await _is_admin(requester_id, db)

    repo = LessonRepository(db)
    lessons = await repo.get_all(
        skip=skip, limit=limit, requester_id=requester_id, is_admin=is_admin
    )
    return lessons


@router.post(
    "/",
    response_model=LessonResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_lesson(
    data: LessonCreate,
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

    if not application.verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя добавить занятие в неподтвержденную заявку",
        )

    from app.api.dependencies import _is_admin
    is_admin = await _is_admin(requester_id, db)
    
    if not is_admin and application.teacher_id != requester_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Вы не являетесь преподавателем этой заявки",
        )

    repo = LessonRepository(db)
    lesson = await repo.create(data)
    
    logger.info(
        "Пользователь id=%d создал занятие id=%d для заявки id=%d",
        requester_id, lesson.lesson_id, data.application_id,
        extra={"user_id": requester_id},
    )
    return lesson


@router.patch(
    "/{lesson_id}/complete",
    response_model=LessonResponse,
    status_code=status.HTTP_200_OK,
)
async def complete_lesson(
    lesson_id: int,
    data: LessonComplete,
    db: DatabaseDependency,
    requester_id: RequireAuth,
):
    repo = LessonRepository(db)
    lesson = await repo.get_by_id(lesson_id)
    
    if lesson is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Занятие не найдено",
        )

    if lesson.status == "completed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Занятие уже завершено",
        )

    from app.api.dependencies import _is_admin
    is_admin = await _is_admin(requester_id, db)
    
    if not is_admin and lesson.application.teacher_id != requester_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Только назначенный преподаватель может завершить занятие",
        )

    updated_lesson = await repo.complete(lesson_id, data)
    
    logger.info(
        "Преподаватель id=%d завершил занятие id=%d", 
        requester_id, lesson_id,
        extra={"user_id": requester_id},
    )
    return updated_lesson
