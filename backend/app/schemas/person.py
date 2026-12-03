from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.core.constants import PersonConsts


class RoleResponse(BaseModel):
    role_id: int
    name: str

    class Config:
        from_attributes = True


class PersonBase(BaseModel):
    full_name: str = Field(..., max_length=PersonConsts.FULL_NAME_LENGTH)
    email: EmailStr
    phone: str = Field(..., max_length=PersonConsts.PHONE_LENGTH)
    specialization: str = Field(..., max_length=PersonConsts.SPECIALIZATION_LENGTH)


class PersonUpdate(BaseModel):
    full_name: Optional[str] = Field(None, max_length=PersonConsts.FULL_NAME_LENGTH)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=PersonConsts.PHONE_LENGTH)
    specialization: Optional[str] = Field(None, max_length=PersonConsts.SPECIALIZATION_LENGTH)


class PersonRolesUpdate(BaseModel):
    role_ids: List[int] = Field(..., min_length=1)

    @field_validator("role_ids")
    @classmethod
    def role_ids_must_be_unique(cls, role_ids: List[int]) -> List[int]:
        if len(role_ids) != len(set(role_ids)):
            raise ValueError("Идентификаторы ролей не должны повторяться")
        return role_ids


class PersonResponse(PersonBase):
    person_id: int
    roles: List[RoleResponse] = []

    class Config:
        from_attributes = True
