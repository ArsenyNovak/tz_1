from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class SwimmerRegistration(BaseModel):

    first_name: str
    last_name: str
    email: EmailStr
    password:  str = Field(..., min_length=8, max_length=15, description="Пароль, от 8 до 15 знаков")


class SwimmerLogin(BaseModel):

    email: EmailStr
    password:  str = Field(..., min_length=8, max_length=15, description="Пароль, от 8 до 15 знаков")


class SwimmerORM(BaseModel):

    id: int
    first_name: str
    last_name: str
    email: EmailStr
    created_at: datetime
    updated_at: datetime
    is_admin: bool

    model_config = ConfigDict(from_attributes=True)


class SwimmerUpdate(BaseModel):

    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None