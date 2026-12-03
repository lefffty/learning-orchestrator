import logging

from fastapi import HTTPException, status
from fastapi.routing import APIRouter

from app.api.dependencies import (DatabaseDependency, RequireAdmin,
                                  RequireSelfOrAdmin)
from app.models.person import Person
from app.repositories.role import RoleRepository
from app.repositories.user import UserRepository
from app.schemas.person import PersonResponse, PersonRolesUpdate, PersonUpdate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/persons", tags=["persons"])


def person_response(person: Person) -> dict[str, object]:
    return {
        "person_id": person.person_id,
        "full_name": person.full_name,
        "phone": person.phone,
        "email": person.email,
        "specialization": person.specialization,
        "roles": [
            {"role_id": person_role.role.role_id, "name": person_role.role.name}
            for person_role in person.person_roles
        ],
    }


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=list[PersonResponse],
)
async def get_persons(
    db: DatabaseDependency,
    requester_id: RequireAdmin,
    skip: int = 0,
    limit: int = 100,
):
    user_repo = UserRepository(db)
    persons = await user_repo.get_all(skip=skip, limit=limit)
    logger.info("Пользователь с id=%s запросил список пользователей", requester_id, extra={"user_id": requester_id})
    return [person_response(person) for person in persons]


@router.get(
    "/{person_id}",
    status_code=status.HTTP_200_OK,
    response_model=PersonResponse,
)
async def get_person(
    person_id: int,
    db: DatabaseDependency,
    requester_id: RequireSelfOrAdmin,
):
    repo = UserRepository(db)
    person = await repo.get_by_id(person_id)
    if not person:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    logger.info("Запрошена информация о пользователе id=%d пользователем id=%d", person_id, requester_id, extra={"user_id": requester_id})
    return person_response(person)


@router.patch(
    "/{person_id}",
    status_code=status.HTTP_200_OK,
    response_model=PersonResponse,
)
async def update_person(
    person_id: int,
    person_data: PersonUpdate,
    db: DatabaseDependency,
    requester_id: RequireSelfOrAdmin
):
    user_repo = UserRepository(db)

    updated_person = await user_repo.update(person_id, person_data)
    if not updated_person:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    updated_person = await user_repo.get_by_id(person_id)
    logger.info(
        "Пользователь с id=%d обновил данные пользователя id=%d",
        requester_id, person_id, extra={"user_id": requester_id}
    )
    return person_response(updated_person)


@router.put(
    "/{person_id}/roles",
    status_code=status.HTTP_200_OK,
    response_model=PersonResponse,
)
async def replace_person_roles(
    person_id: int,
    data: PersonRolesUpdate,
    db: DatabaseDependency,
    requester_id: RequireAdmin,
):
    user_repo = UserRepository(db)
    person = await user_repo.get_by_id(person_id)
    if person is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден",
        )

    role_repo = RoleRepository(db)
    requested_role_ids = set(data.role_ids)
    existing_role_ids = await role_repo.get_existing_ids(data.role_ids)
    if existing_role_ids != requested_role_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Одна или несколько ролей не найдены",
        )

    admin_role_id = await role_repo.get_admin_id()
    current_role_ids = {person_role.role_id for person_role in person.person_roles}
    removes_admin_role = (
        admin_role_id is not None
        and admin_role_id in current_role_ids
        and admin_role_id not in requested_role_ids
    )
    if removes_admin_role and (
        requester_id == person_id or await role_repo.count_persons(admin_role_id) <= 1
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "Нельзя снять роль единственного администратора "
                "или собственную роль администратора"
            ),
        )

    updated_person = await user_repo.replace_roles(person_id, requested_role_ids)
    logger.info(
        "Админ id=%d изменил роли пользователя id=%d",
        requester_id, person_id, extra={"user_id": requester_id},
    )
    return person_response(updated_person)


@router.delete(
    "/{person_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_person(
    person_id: int,
    db: DatabaseDependency,
    requester_id: RequireAdmin
):
    user_repo = UserRepository(db)
    success = await user_repo.delete(person_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    logger.info("Администратор id=%s удалил пользователя id=%d", requester_id, person_id, extra={"user_id": requester_id})
    return None
