import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import (DatabaseDependency, RequireAdmin,
                                  RequireAuth)
from app.repositories.course import CourseRepository
from app.schemas.course import CourseCreate, CourseResponse, CourseUpdate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get(
    "/",
    response_model=list[CourseResponse],
    status_code=status.HTTP_200_OK,
)
async def get_courses(
    db: DatabaseDependency,
    requester_id: RequireAuth,
    skip: int = 0,
    limit: int = 100,
):
    repo = CourseRepository(db)
    courses = await repo.get_all(skip=skip, limit=limit)
    logger.info(
        "Пользователь id=%d запросил список курсов", requester_id,
        extra={"user_id": requester_id},
    )
    return courses


@router.get(
    "/{course_id}",
    response_model=CourseResponse,
    status_code=status.HTTP_200_OK,
)
async def get_course(course_id: int, db: DatabaseDependency, requester_id: RequireAuth):
    repo = CourseRepository(db)
    course = await repo.get_by_id(course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Курс не найден",
        )
    return course


@router.post(
    "/",
    response_model=CourseResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_course(
    data: CourseCreate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = CourseRepository(db)

    if await repo.get_by_name(data.name) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Курс с таким названием уже существует",
        )

    course = await repo.create(data)
    logger.info(
        "Админ id=%d создал курс id=%d (%s)",
        requester_id, course.course_id, course.name,
        extra={"user_id": requester_id},
    )
    return course


@router.patch(
    "/{course_id}",
    response_model=CourseResponse,
    status_code=status.HTTP_200_OK,
)
async def update_course(
    course_id: int,
    data: CourseUpdate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = CourseRepository(db)

    course = await repo.get_by_id(course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Курс не найден",
        )

    if data.name is not None and data.name != course.name:
        conflict = await repo.get_by_name(data.name)
        if conflict is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Курс с таким названием уже существует",
            )

    updated = await repo.update(course_id, data)
    logger.info(
        "Админ id=%d обновил курс id=%d", requester_id, course_id,
        extra={"user_id": requester_id},
    )
    return updated


@router.delete(
    "/{course_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_course(
    course_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    repo = CourseRepository(db)

    course = await repo.get_by_id(course_id)
    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Курс не найден",
        )

    if await repo.has_applications(course_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Нельзя удалить курс, по которому есть заявки",
        )

    await repo.delete(course_id)
    logger.info(
        "Админ id=%d удалил курс id=%d", requester_id, course_id,
        extra={"user_id": requester_id},
    )
    return None
