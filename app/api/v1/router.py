from fastapi import APIRouter

from app.api.v1.routes.book_routes import router as book_router

api_router = APIRouter()

api_router.include_router(book_router)
