from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class AccessTokenDTO(BaseModel):
    token: str
    expires_at: datetime


class RefreshTokenDTO(BaseModel):
    token: str
    expires_at: datetime
    jti: str


class JWTTokensDTO(BaseModel):
    access_token: AccessTokenDTO
    refresh_token: RefreshTokenDTO


class AccessTokenPayload(BaseModel):
    user_id: str


class RefreshTokenPayload(BaseModel):
    user_id: str
    jti: str


class TokenOutModel(BaseModel):
    access_token: str
    refresh_token: str


class LoginUserModel(BaseModel):
    email: EmailStr
    password: str


class VerifyCodeModel(BaseModel):
    email: EmailStr
    code: int = Field(ge=100000, le=999999)
