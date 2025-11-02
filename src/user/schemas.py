import re
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from src.user.enums import UserRole


class UserProfileUpdateModel(BaseModel):
    first_name: str | None
    last_name: str | None


class UserProfileOutModel(BaseModel):
    id: UUID
    first_name: str | None
    last_name: str | None
    email: EmailStr
    role: UserRole
    is_verified: bool

    model_config = ConfigDict(from_attributes=True)


class UserCreateModel(BaseModel):
    first_name: str | None = Field(max_length=50)
    last_name: str | None = Field(max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, value: str) -> str:
        """
        Validates password complexity:
        - containes uppder & lower case letters
        - contains digits
        - no spaces
        """
        if " " in value:
            raise ValueError("Password must not contain spaces")
        if not re.search(r"[A-Z]", value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", value):
            raise ValueError("Password must contain at least one digin")
        return value


class UserDataDTO(BaseModel):
    id: UUID
    first_name: str | None
    last_name: str | None
    email: EmailStr
    password_hash: str
    role: UserRole
    is_verified: bool

    model_config = ConfigDict(from_attributes=True)
