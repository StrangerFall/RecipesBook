from sqlalchemy import select
from sqlalchemy.orm import selectinload, joinedload
from starlette import status

from db.database import SessionDep
from db.models.models import Recipes, Categories, RecipeIngredient
from db.schemas.RecipeSchema import AddRecipeSchema


class RecipeService:
    def __init__(self, session: SessionDep):
        self.session = session

    async def get_recipes(self):
        stmt = (
            select(Recipes)
            .options(
                joinedload(Recipes.author),
                joinedload(Recipes.category),
                selectinload(Recipes.recipe_ingredient).joinedload(RecipeIngredient.ingredient),
                selectinload(Recipes.recipe_ingredient).joinedload(RecipeIngredient.unit)
            )
        )

        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def add_recipe(self, data: AddRecipeSchema, author_id: int):
        new_recipe = Recipes(
            author_id = author_id,
            **data.model_dump()
        )
        self.session.add(new_recipe)
        await self.session.commit()
        return status.HTTP_201_CREATED

    async def search_recipe_by_title(self, title: str):
        stmt = (
            select(Recipes)
            .options(
                joinedload(Recipes.author),
                joinedload(Recipes.category),
                selectinload(Recipes.recipe_ingredient).joinedload(RecipeIngredient.ingredient),
                selectinload(Recipes.recipe_ingredient).joinedload(RecipeIngredient.unit),
            )
            .where(Recipes.title.ilike(f"%{title}%"))
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()
