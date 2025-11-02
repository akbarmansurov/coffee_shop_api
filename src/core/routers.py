from fastapi import APIRouter

from src.admin.routers import router as admin_router
from src.auth.routers import router as auth_router
from src.user.routers import router as user_router

v1 = APIRouter()


v1.include_router(user_router, prefix="/users", tags=["users"])
v1.include_router(auth_router, prefix="/auth", tags=["auth"])
v1.include_router(admin_router, prefix="/admin", tags=["admin"])
