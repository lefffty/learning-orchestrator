from typing import Optional

from pydantic import BaseModel, Field

from app.core.constants import RoleConsts


class RoleCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=RoleConsts.NAME_LENGTH)


class RoleUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=RoleConsts.NAME_LENGTH)


class RoleResponse(BaseModel):
    role_id: int
    name: str

    class Meta:
        orm_mode = True
