from typing import Optional

from pydantic import BaseModel, Field

from app.core.constants import TypeProcessConsts


class TypeProcessCreate(BaseModel):
    name: str = Field(..., max_length=TypeProcessConsts.NAME_LENGTH)
    short_name: str = Field(..., max_length=TypeProcessConsts.SHORT_NAME_LENGTH)
    version: int = Field(1, ge=1)
    is_published: bool = False

class TypeProcessUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=TypeProcessConsts.NAME_LENGTH)
    short_name: Optional[str] = Field(None, max_length=TypeProcessConsts.SHORT_NAME_LENGTH)
    version: Optional[int] = Field(None, ge=1)
    is_published: Optional[bool] = None

class TypeProcessResponse(BaseModel):
    type_process_id: int
    name: str
    short_name: str
    version: int
    is_published: bool

    class Config:
        from_attributes = True
