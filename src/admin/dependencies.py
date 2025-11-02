from fastapi import Depends

from src.admin.service import AdminService
from src.user.dependencies import get_user_service
from src.user.service import UserService


def get_admin_service(
    user_service: UserService = Depends(get_user_service),
) -> AdminService:
    return AdminService(user_service)
