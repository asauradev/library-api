from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException, status

from app.repositories.book_repository import BookRepository
from app.schemas.book_schema import BookCreate, BookUpdate


def serialize_book(book: dict) -> dict:
    return {
        "id": str(book["_id"]),
        "title": book["title"],
        "isbn": book["isbn"],
        "author": book["author"],
        "publication_year": book["publication_year"],
        "publisher": book.get("publisher"),
        "description": book.get("description"),
        "total_copies": book["total_copies"],
        "available_copies": book["available_copies"],
        "created_at": book["created_at"],
        "updated_at": book["updated_at"],
    }


class BookService:
    def __init__(self, repository: BookRepository):
        self.repository = repository

    async def create_book(self, book_create: BookCreate) -> dict:
        existing_book = await self.repository.find_by_isbn(book_create.isbn)

        if existing_book:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A book with this ISBN already exists",
            )

        now = datetime.now(timezone.utc)

        book_data = book_create.model_dump()

        if book_data["available_copies"] is None:
            book_data["available_copies"] = book_data["total_copies"]

        if book_data["available_copies"] > book_data["total_copies"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="available_copies cannot be greater than total_copies",
            )

        book_data["created_at"] = now
        book_data["updated_at"] = now

        book = await self.repository.create(book_data)
        return serialize_book(book)

    async def list_books(self, skip: int = 0, limit: int = 20) -> list[dict]:
        books = await self.repository.find_all(skip=skip, limit=limit)
        return [serialize_book(book) for book in books]

    async def get_book(self, book_id: str) -> dict:
        self._validate_object_id(book_id)

        book = await self.repository.find_by_id(book_id)

        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found",
            )

        return serialize_book(book)

    async def update_book(self, book_id: str, book_update: BookUpdate) -> dict:
        self._validate_object_id(book_id)

        current_book = await self.repository.find_by_id(book_id)

        if not current_book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found",
            )

        update_data = book_update.model_dump(exclude_unset=True)

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No data provided to update",
            )

        if "isbn" in update_data and update_data["isbn"] != current_book["isbn"]:
            existing_book = await self.repository.find_by_isbn(update_data["isbn"])

            if existing_book:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="A book with this ISBN already exists",
                )

        total_copies = update_data.get("total_copies", current_book["total_copies"])
        available_copies = update_data.get(
            "available_copies",
            current_book["available_copies"],
        )

        if available_copies > total_copies:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="available_copies cannot be greater than total_copies",
            )

        update_data["updated_at"] = datetime.now(timezone.utc)

        updated_book = await self.repository.update(book_id, update_data)

        return serialize_book(updated_book)

    async def delete_book(self, book_id: str) -> None:
        self._validate_object_id(book_id)

        deleted = await self.repository.delete(book_id)

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Book not found",
            )

    @staticmethod
    def _validate_object_id(book_id: str) -> None:
        if not ObjectId.is_valid(book_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid book id",
            )
