from typing import Annotated

from authx import TokenPayload
from fastapi import APIRouter, Depends

from core.config import security
from db.schemas.AuthSchemas import AddUserSchema, LoginSchema
from db.schemas.RecipeSchema import AddRecipeSchema
from db.services.auth_service import AuthService
from db.services.recipe_service import RecipeService

router = APIRouter(
    prefix="/api/v1/recipes",
    tags=["Recipes"],
)

RecipeServiceDep = Annotated[RecipeService, Depends(RecipeService)]

@router.get("/")
async def get_recipes(service: RecipeServiceDep):
    return await service.get_recipes()

@router.post("/")
async def create_recipe(data: AddRecipeSchema,service: RecipeServiceDep, payload: TokenPayload = Depends(security.access_token_required)):
    return await service.add_recipe(data, int(payload.sub))

@router.get("/{title}")
async def get_recipe(title: str, service: RecipeServiceDep):
    return await service.search_recipe_by_title(title)