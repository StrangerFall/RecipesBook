import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from api.auth_route import router as auth_router
from api.recipe_route import router as recipe_router
from core.config import settings

app = FastAPI()
app.include_router(auth_router)
app.include_router(recipe_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
)

def main():
    ...

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)