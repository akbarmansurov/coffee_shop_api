from uuid import UUID

from fastapi import APIRouter, Depends, Query, status

from src.admin.dependencies import get_admin_service
from src.admin.service import AdminService
from src.auth.dependencies import UserAuthDependency
from src.core.pagination import PaginatedResponse
from src.user.enums import UserRole
from src.user.schemas import UserProfileOutModel, UserProfileUpdateModel

router = APIRouter()


@router.get(
    "/users/{id}",
    summary="Get user by ID ( admin only )",
    description=(
        "Retrieves deatiled profile information for a specific user by their **UUID**.\n\n"
        "**Access level:**\n"
        "- Available **only for administrators**.\n\n"
        "**Response fields:**\n"
        "- 'id', 'email', 'first_name', 'last_name', 'role' and verification status. \n\n"
        "**Errors:**\n"
        "- '401 Unauthorized': Invalid or expired token\n"
        "- '403 Forbidden': Insufficicent privileges ( non admin user )\n"
        "- '404 Not Found': User with the given ID not found\n\n"
        "**Typical use case:**\n"
        "Used by admin panels or back-office dashboards to view user details."
    ),
    status_code=status.HTTP_200_OK,
    response_model=UserProfileOutModel,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Cound not validate credentials or token has been expired."
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Admin privileges required to access this resource."
        },
        status.HTTP_404_NOT_FOUND: {"description": "User with the given ID not found."},
    },
)
async def get_user_by_id(
    id: UUID,
    admin_service: AdminService = Depends(get_admin_service),
    current_user: UserProfileOutModel = Depends(UserAuthDependency(UserRole.admin)),
) -> UserProfileOutModel:
    return await admin_service.get_user_by_id(id)


@router.delete(
    "/users/{id}",
    summary="Delete user by ID ( admin only )",
    description=(
        "Deletes a user account by their **UUID**.\n\n"
        "**Access level:**\n"
        "- Available **only for administrators**.\n\n"
        "**Behavior:**\n"
        "- The user is permanently removed from the database.\n\n"
        "**Errors:**\n"
        "- '401 Unauthorized': Invalid or expired token\n"
        "- '403 Forbidden': Insufficicent privileges ( non admin user )\n"
        "- '404 Not Found': User with the given ID not found\n\n"
        "**Typical use case:**\n"
        "Used by admin dashboards or moderations tools to remove inactive or malicious accounts."
    ),
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Cound not validate credentials or token has been expired."
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Admin privileges required to access this resource."
        },
        status.HTTP_404_NOT_FOUND: {"description": "User with the given ID not found."},
        status.HTTP_204_NO_CONTENT: {
            "description": "User deleted successfully. No response body is returned"
        },
    },
)
async def delete_user_by_id(
    id: UUID,
    admin_service: AdminService = Depends(get_admin_service),
    current_user: UserProfileOutModel = Depends(UserAuthDependency(UserRole.admin)),
) -> None:
    await admin_service.delete_user(id)
    return None


@router.get(
    "/users",
    summary="List all users ( admin only )",
    description=(
        "Retrieves a paginated list of all registered users.\n\n"
        "**Access level:**\n"
        "- Available **only for administrators**.\n\n"
        "**Query parameters:**\n"
        "- 'limit' - number of users to return ( default: 20 )\n"
        "- 'offset' - number of records to skip ( default: 0 )\n"
        "- 'search' - optional search keyword ( filters by email, first_name, or last_name)\n\n"
        "**Response fields:**\n"
        "- List of user profilies: 'id', 'email', 'first_name', 'last_name', 'role' and verification status.\n\n"
        "**Errors:**\n"
        "- '401 Unauthorized': Invalid or expired token\n"
        "- '403 Forbidden': Insufficicent privileges ( non admin user )\n\n"
        "**Typicial use case:**\n"
        "Used by admin dashboards or back-office tools to manage user accounts."
    ),
    response_model=PaginatedResponse[UserProfileOutModel],
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Cound not validate credentials or token has been expired."
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Admin privileges required to access this resource."
        },
    },
)
async def list_users(
    limit: int = Query(
        20, ge=1, le=100, description="Number of users to return ( max 100 )"
    ),
    offset: int = Query(0, ge=0, description="Number of records to skip"),
    search: str | None = Query(
        None, description="Optional search keyword ( email, first_name, last_name)"
    ),
    admin_service: AdminService = Depends(get_admin_service),
    current_user: UserProfileOutModel = Depends(UserAuthDependency(UserRole.admin)),
) -> PaginatedResponse[UserProfileOutModel]:
    return await admin_service.list_users(limit, offset, search)


@router.patch(
    "/users/{id}",
    summary="Update user profile ( admin only )",
    description=(
        "Allows an **admin** to partially update any user's profile.\n\n"
        "**Allowed fields:** `first_name`, `last_name`\n\n"
        "**Access control:**\n"
        "- Only users with role `admin` can perform this action.\n"
        "- Regular users will receive a `403 Forbidden` error.\n\n"
        "**Example request:**\n"
        "```json\n"
        '{ "first_name": "John", "last_name": "Doe" }\n'
        "```"
    ),
    response_model=UserProfileOutModel,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            "description": "Cound not validate credentials or token has been expired."
        },
        status.HTTP_403_FORBIDDEN: {
            "description": "Admin privileges required to access this resource."
        },
        status.HTTP_404_NOT_FOUND: {"description": "User with the given ID not found."},
    },
)
async def update_user_by_id(
    id: UUID,
    data: UserProfileUpdateModel,
    admin_service: AdminService = Depends(get_admin_service),
    current_user: UserProfileOutModel = Depends(UserAuthDependency(UserRole.admin)),
) -> UserProfileOutModel:
    payload = data.model_dump(exclude_unset=True)
    return await admin_service.update_user(id, payload)
