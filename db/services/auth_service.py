from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from core.config import security
from db.models.models import User, Roles

from db.database import SessionDep
from db.schemas.AuthSchemas import AddUserSchema, LoginSchema
from core.hasher import hash_password, check_password


class AuthService:
    def __init__(self, session: SessionDep):
        self.session = session

    async def register(self, data: AddUserSchema):
        existing = await self.session.scalar(select(User).where(User.email == data.email))
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")

        new_user = User(
            email = data.email,
            hashed_password = hash_password(data.password)
        )

        default_role = await self.session.scalar(select(Roles).where(Roles.name == 'Пользователь'))
        if default_role:
            new_user.role.append(default_role)

        self.session.add(new_user)
        await self.session.commit()
        await self.session.refresh(new_user)
        return {
            "access_token": security.create_access_token(uid=str(new_user.id)),
            "token_type": "bearer"
        }

    async def login(self, data: LoginSchema):
        exists = await self.session.scalar(select(User).where(User.email == data.email))
        if exists is None or not check_password(data.password,exists.hashed_password):
            raise HTTPException(status_code=400, detail="Email not registered")

        token = security.create_access_token(uid=str(exists.id))
        return { "access_token": token, "token_type": "bearer" }

    async def get_user_by_id(self, user_id: int):
        stmt = select(User).options(selectinload(User.role)).where(User.id == user_id)
        user = self.session.scalar(stmt)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    async def get_authors(self, skip: int=0, limit: int=20, search: str | None = None):
        stmt = select(User).options(selectinload(User.role)).where(User.role.any(Roles.name == "Автор"))
        if search:
            stmt = stmt.where(User.email.ilike(f"%{search}%"))

        stmt = stmt.offset(skip).limit(limit).order_by(User.id)
        result = self.session.scalars(stmt)
        return result
