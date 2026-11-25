from fastapi import APIRouter, Depends, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database.mongodb import get_database
from app.repositories.book_repository import BookRepository
from app.schemas.book_schema import BookCreate, BookResponse, BookUpdate
from app.services.book_service import BookService

router = APIRouter(prefix="/books", tags=["Books"])


def get_book_service(
    database: AsyncIOMotorDatabase = Depends(get_database),
) -> BookService:
    repository = BookRepository(database)
    return BookService(repository)


@router.post(
    "",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_book(
    book_create: BookCreate,
    service: BookService = Depends(get_book_service),
):
    return await service.create_book(book_create)


@router.get(
    "",
    response_model=list[BookResponse],
)
async def list_books(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: BookService = Depends(get_book_service),
):
    return await service.list_books(skip=skip, limit=limit)


@router.get(
    "/{book_id}",
    response_model=BookResponse,
)
async def get_book(
    book_id: str,
    service: BookService = Depends(get_book_service),
):
    return await service.get_book(book_id)


@router.put(
    "/{book_id}",
    response_model=BookResponse,
)
async def update_book(
    book_id: str,
    book_update: BookUpdate,
    service: BookService = Depends(get_book_service),
):
    return await service.update_book(book_id, book_update)


@router.delete(
    "/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_book(
    book_id: str,
    service: BookService = Depends(get_book_service),
):
    await service.delete_book(book_id)
