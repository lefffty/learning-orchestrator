from pydantic import BaseModel, EmailStr, Field

from app.schemas.role import RoleResponse


class UserRegister(BaseModel):
    full_name: str      = Field(description="ФИО")
    email: EmailStr     = Field(description="Электронная почта пользователя")
    phone: str          = Field(description="Телефонный номер")
    password: str       = Field(description="Пароль пользователя")
    specialization: str = Field(description="Специализация пользователя")

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "pablo@example.com",
                "full_name": "Sherepa Pavel Andreevich",
                "password": "pavel_sh2004",
                "phone": "+7 (921) 890-07-27",
                "specialization": "Специализация пользователя",
            }
        }
    }


class UserResponse(BaseModel):
    person_id: int      = Field(gt=0, description="Идентификатор")
    email: EmailStr     = Field(description="Электронная почта пользователя")
    full_name: str      = Field(description="ФИО")
    phone: str          = Field(description="Телефонный номер")
    specialization: str = Field(description="Специализация пользователя")

    model_config = {
        "json_schema_extra": {
            "example": {
                "person_id": 1,
                "email": "pablo@example.com",
                "full_name": "Sherepa Pavel Andreevich",
                "phone": "+7 (921) 890-07-27",
                "specialization": "Специализация пользователя",
            }
        }
    }


class UserMe(BaseModel):
    person_id: int      = Field(gt=0, description="Идентификатор")
    full_name: str      = Field(description="ФИО")
    phone: str          = Field(description="Телефонный номер")
    email: EmailStr     = Field(description="Электронная почта пользователя")
    specialization: str = Field(description="Специализация пользователя")
    roles: list[RoleResponse] = Field(default_factory=list)

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "person_id": 1,
            "email": "pablo@example.com",
            "full_name": "Sherepa Pavel Andreevich",
            "phone": "+7 (921) 890-07-27",
            "specialization": "Специализация пользователя",
        }
    }
