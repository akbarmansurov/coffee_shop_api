from fastapi import status


class AppException(Exception):
    status_code = status.HTTP_400_BAD_REQUEST
    message = "Unexcepted error"

    def __init__(self, detail: str | None = None):
        super().__init__(detail or self.message)
        self.detail = detail or self.message


class NotFoundError(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    message = "Object not found"


class ConflictError(AppException):
    status_code = status.HTTP_409_CONFLICT
    message = "Conflict"


class TokenExpiredError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    message = "Token has been expired"


class InvalidTokenError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    message = "Could not validate credentials"


class WrongTokenTypeError(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    message = "Wrong token type"


class PermissionDeniedError(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    message = "Permission denied"


class NotVerifiedError(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    message = "Email not verified"


class RevokedTokenError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    message = "Refresh token has been revoked"


class InvalidCredentialsError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    message = "Invalid credentials"


class InvalidOTPError(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    message = "Invalid OTP"


class BadRequestError(AppException):
    status_code = status.HTTP_400_BAD_REQUEST
    message = "Invalid request data"
