from fastapi import APIRouter, Depends, status

from src.auth.dependencies import UserAuthDependency
from src.user.dependencies import get_user_service
from src.user.schemas import (UserCreateModel, UserProfileOutModel,
                              UserProfileUpdateModel)
from src.user.service import UserService

router = APIRouter()


@router.post(
    "/signup",
    summary="Register a new user account",
    description=(
        "Creates a new user profile using **email** and **password** credentials.\n\n"
        "**Password requirements:**\n"
        "- At least 8 characters\n"
        "- Contains lowercase and uppercase letters\n"
        "- Contains digits\n"
        "- No spaces allowed\n\n"
        "**Optional fields:**\n"
        "- 'first_name'\n"
        "- 'last_name'\n\n"
        "If the email already exists - a '409 Conflict' error is returned."
    ),
    response_model=UserProfileOutModel,
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_409_CONFLICT: {"description": "User with this email already exist."}
    },
)
async def signup_user(
    user_form_data: UserCreateModel,
    user_service: UserService = Depends(get_user_service),
) -> UserProfileOutModel:
    return await user_service.create_user(user_form_data)


@router.get(
    "/me",
    summary="Get current user's profile",
    description=(
        "Returns the profile information or the current authenticated user.\n\n"
        "**Authorixation:**\n"
        "- Requires a valid **Bearer access token** in the 'Authorization' header.\n"
        "- If the token is missing, invalid or expired - a '401 Unauthorized' error will be returned.\n\n"
        "**Response fields:**\n"
        "- 'email', 'first_name', 'last_name', 'role', and verification status.\n\n"
        "**Typical use case:**\n"
        "Used by frontend clients to display user information after login"
    ),
    response_model=UserProfileOutModel,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Could not validate credentials or token has been expired"
        }
    },
)
async def get_profile(
    current_user: UserProfileOutModel = Depends(UserAuthDependency()),
) -> UserProfileOutModel:
    return current_user


@router.patch(
    "/me",
    summary="Partially update user data",
    description=(
        "Allows the currently authenticated user to partially update their profile.\n\n"
        "**Allowed fields:** `first_name`, `last_name`\n\n"
        "If the token is invalid, a 401 Unauthorized error is returned.\n\n"
        "**Example request:**\n"
        "```json\n"
        '{ "first_name": "John", "last_name": "John" }\n'
        "```"
    ),
    response_model=UserProfileOutModel,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Could not validate credentials or token has been expired"
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "You are not allowed to modify another user's profile."
        },
        status.HTTP_404_NOT_FOUND: {
            "description": "User with the given ID was not found"
        },
    },
)
async def update_own_profile(
    data: UserProfileUpdateModel,
    user_service: UserService = Depends(get_user_service),
    current_user: UserProfileOutModel = Depends(UserAuthDependency()),
) -> UserProfileOutModel:
    payload = data.model_dump(exclude_unset=True)
    return await user_service.update_user(current_user.id, payload)
