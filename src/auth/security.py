import uuid
from datetime import datetime, timedelta

import jwt

from src.auth.schemas import (AccessTokenDTO, AccessTokenPayload,
                              RefreshTokenDTO, RefreshTokenPayload)
from src.core.config import settings
from src.core.errors import (InvalidTokenError, TokenExpiredError,
                             WrongTokenTypeError)


def create_access_token(data: dict) -> AccessTokenDTO:
    expire = datetime.now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    data["exp"] = int(expire.timestamp())
    data["mode"] = "access_token"

    encoded_jwt = jwt.encode(data, settings.JWT_PRIVATE_KEY, settings.JWT_ALGORITHM)

    return AccessTokenDTO(token=encoded_jwt, expires_at=expire)


def create_refresh_tolken(data: dict) -> RefreshTokenDTO:
    expire = datetime.now() + timedelta(minutes=settings.REFRESH_TOKEN_EXPIRE_MINUTES)
    data["exp"] = int(expire.timestamp())
    data["mode"] = "refresh_token"
    data["jti"] = str(uuid.uuid4())

    encoded_jwt = jwt.encode(data, settings.JWT_PRIVATE_KEY, settings.JWT_ALGORITHM)

    return RefreshTokenDTO(token=encoded_jwt, expires_at=expire, jti=data["jti"])


def _decode_token(token: str, excepted_mode: str) -> dict:
    try:
        payload = jwt.decode(
            token, key=settings.JWT_PUBLIC_KEY, algorithms=settings.JWT_ALGORITHM
        )
        if payload.get("mode") != excepted_mode or "sub" not in payload:
            raise WrongTokenTypeError("Permission denied.")
        return payload

    except jwt.ExpiredSignatureError:
        raise TokenExpiredError("Token has been expired.")

    except jwt.InvalidTokenError:
        raise InvalidTokenError("Could not validate credentials.")


def decode_access_token(token: str) -> AccessTokenPayload:
    payload = _decode_token(token=token, excepted_mode="access_token")
    return AccessTokenPayload(user_id=payload["sub"])


def decode_refresh_token(token: str) -> RefreshTokenPayload:
    payload = _decode_token(token=token, excepted_mode="refresh_token")
    return RefreshTokenPayload(user_id=payload["sub"], jti=payload["jti"])
