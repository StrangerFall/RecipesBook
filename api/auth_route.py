from typing import Annotated

from fastapi import APIRouter, Depends

from db.schemas.AuthSchemas import AddUserSchema, LoginSchema
from db.services.auth_service import AuthService

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Auth"],
)

AuthServiceDep = Annotated[AuthService, Depends(AuthService)]

@router.post("/register")
async def register_user(user: AddUserSchema, service:AuthServiceDep):
    return await service.register(user)

@router.post("/login")
async def login_user(user: LoginSchema, service:AuthServiceDep):
    return await service.login(user)