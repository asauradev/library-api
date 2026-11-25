from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument


class BookRepository:
    def __init__(self, database: AsyncIOMotorDatabase):
        self.collection = database["books"]

    async def create(self, book_data: dict[str, Any]) -> dict[str, Any]:
        result = await self.collection.insert_one(book_data)
        book = await self.collection.find_one({"_id": result.inserted_id})
        return book

    async def find_all(self, skip: int = 0, limit: int = 20) -> list[dict[str, Any]]:
        cursor = (
            self.collection
            .find()
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )
        return await cursor.to_list(length=limit)

    async def find_by_id(self, book_id: str) -> dict[str, Any] | None:
        return await self.collection.find_one({"_id": ObjectId(book_id)})

    async def find_by_isbn(self, isbn: str) -> dict[str, Any] | None:
        return await self.collection.find_one({"isbn": isbn})

    async def update(self, book_id: str, book_data: dict[str, Any]) -> dict[str, Any] | None:
        return await self.collection.find_one_and_update(
            {"_id": ObjectId(book_id)},
            {"$set": book_data},
            return_document=ReturnDocument.AFTER,
        )

    async def delete(self, book_id: str) -> bool:
        result = await self.collection.delete_one({"_id": ObjectId(book_id)})
        return result.deleted_count == 1
