from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    isbn: str = Field(..., min_length=3, max_length=30)
    author: str = Field(..., min_length=1, max_length=150)
    publication_year: int = Field(..., ge=0, le=2100)
    publisher: Optional[str] = Field(default=None, max_length=150)
    description: Optional[str] = Field(default=None, max_length=1000)
    total_copies: int = Field(..., ge=0)
    available_copies: Optional[int] = Field(default=None, ge=0)


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    isbn: Optional[str] = Field(default=None, min_length=3, max_length=30)
    author: Optional[str] = Field(default=None, min_length=1, max_length=150)
    publication_year: Optional[int] = Field(default=None, ge=0, le=2100)
    publisher: Optional[str] = Field(default=None, max_length=150)
    description: Optional[str] = Field(default=None, max_length=1000)
    total_copies: Optional[int] = Field(default=None, ge=0)
    available_copies: Optional[int] = Field(default=None, ge=0)


class BookResponse(BaseModel):
    id: str
    title: str
    isbn: str
    author: str
    publication_year: int
    publisher: Optional[str] = None
    description: Optional[str] = None
    total_copies: int
    available_copies: int
    created_at: datetime
    updated_at: datetime
