from datetime import datetime

from pydantic import BaseModel, Field


class AddRecipeSchema(BaseModel):
    title: str = Field(max_length=50)
    cooking_time_minutes: int
    servings: int
    status: str | None = None
    category_id:int
    description: str
    image_url: str
    created_at: datetime