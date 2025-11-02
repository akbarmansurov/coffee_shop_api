from fastapi import APIRouter, Depends, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.auth.dependencies import get_auth_service
from src.auth.schemas import LoginUserModel, TokenOutModel, VerifyCodeModel
from src.auth.service import AuthService
from src.core.errors import InvalidTokenError

router = APIRouter()

token_bearer = HTTPBearer(auto_error=False)


@router.post(
    "/login",
    summary="User login and token issuance",
    description=(
        "Authenticates a user using their **email** and **password** credentials.\n\n"
        "**On success:** returns a pair of JWT tokens ('access token', 'refresh_token').\n\n"
        "**Access token:**\n"
        "- Short-lived ( 30 minutes )\n"
        "- Used for accessing protected endpoints via the 'Authorixation: Bearer <token> headers\n\n"
        "**Refresh token:**\n"
        "- Long lived ( 14 days)\n"
        "- Used to obtain new access tokens when the previous one expires\n\n"
    ),
    response_model=TokenOutModel,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_401_UNAUTHORIZED: {"description": "Invalid email or password."}
    },
)
async def login_user(
    data: LoginUserModel,
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenOutModel:
    return await auth_service.authenticate_user(
        email=data.email, password=data.password
    )


@router.post(
    "/refresh",
    summary="Refresh expired access token",
    description=(
        "Generates a new **access** and **refresh** token pair using a valid refresh token.\n\n"
        "**Usage:**\n"
        "- Send the refresh token in the header: 'Authorization: Bearer <token>'\n\n"
        "**Notes:**\n"
        "- Refresh tokens are long lived ( 14 days )\n"
        "- Access tokens are short-lived ( 30 minutes )\n\n"
        "If the refresh token is missing, expired, or invalid - a '401 Unauthorized' error is returned."
    ),
    response_model=TokenOutModel,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Could not validate credentials or token has been expired"
        }
    },
)
async def get_access_by_refresh(
    cred: HTTPAuthorizationCredentials = Security(token_bearer),
    auth_service: AuthService = Depends(get_auth_service),
) -> TokenOutModel:
    if not cred:
        raise InvalidTokenError(
            "Not authenticated. Authorization header missing or invalid"
        )
    return await auth_service.rotate_refresh_token(cred.credentials)


@router.post(
    "/verify",
    summary="Verify email and activate account",
    description=(
        "Validates the **email verification code** sent to the user's inbox.\n\n"
        "**On success:** issues a new pair of JWT tokens ('access_token', 'refresh_token')"
        "and marks the user as verified.\n\n"
        "**Failure cases:**\n"
        "- Invalid verification code\n"
        "- Code expirred"
    ),
    response_model=TokenOutModel,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "description": "Invalid or expired verification code"
        }
    },
)
async def verify_email(
    data: VerifyCodeModel, auth_service: AuthService = Depends(get_auth_service)
) -> TokenOutModel:
    return await auth_service.verify_and_issue_tokens(email=data.email, code=data.code)
