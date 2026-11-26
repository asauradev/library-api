from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database.mongodb import get_database
from app.repositories.book_repository import BookRepository
from app.schemas.book_schema import BookCreate, BookUpdate
from app.services.book_service import BookService

router = APIRouter(tags=["Web"])

templates = Jinja2Templates(directory="app/templates")


def get_book_service(
    database: AsyncIOMotorDatabase = Depends(get_database),
) -> BookService:
    repository = BookRepository(database)
    return BookService(repository)


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={
            "title": "Inicio",
        },
    )


@router.get("/books", response_class=HTMLResponse)
async def list_books_page(
    request: Request,
    service: BookService = Depends(get_book_service),
):
    books = await service.list_books(skip=0, limit=100)

    return templates.TemplateResponse(
        request=request,
        name="books/list.html",
        context={
            "title": "Libros",
            "books": books,
            "error": None,
        },
    )


@router.get("/books/new", response_class=HTMLResponse)
async def create_book_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="books/create.html",
        context={
            "title": "Nuevo libro",
            "error": None,
            "form": {},
        },
    )


@router.post("/books", response_class=HTMLResponse)
async def create_book_action(
    request: Request,
    title: str = Form(...),
    isbn: str = Form(...),
    author: str = Form(...),
    publication_year: int = Form(...),
    publisher: str | None = Form(None),
    description: str | None = Form(None),
    total_copies: int = Form(...),
    available_copies: int = Form(...),
    service: BookService = Depends(get_book_service),
):
    form_data = {
        "title": title,
        "isbn": isbn,
        "author": author,
        "publication_year": publication_year,
        "publisher": publisher,
        "description": description,
        "total_copies": total_copies,
        "available_copies": available_copies,
    }

    try:
        book_create = BookCreate(**form_data)
        await service.create_book(book_create)
    except HTTPException as exc:
        return templates.TemplateResponse(
            request=request,
            name="books/create.html",
            context={
                "title": "Nuevo libro",
                "error": exc.detail,
                "form": form_data,
            },
            status_code=exc.status_code,
        )
    except Exception:
        return templates.TemplateResponse(
            request=request,
            name="books/create.html",
            context={
                "title": "Nuevo libro",
                "error": "No se ha podido crear el libro",
                "form": form_data,
            },
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return RedirectResponse(
        url="/books",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/books/{book_id}/edit", response_class=HTMLResponse)
async def edit_book_page(
    book_id: str,
    request: Request,
    service: BookService = Depends(get_book_service),
):
    try:
        book = await service.get_book(book_id)
    except HTTPException as exc:
        books = await service.list_books(skip=0, limit=100)

        return templates.TemplateResponse(
            request=request,
            name="books/list.html",
            context={
                "title": "Libros",
                "books": books,
                "error": exc.detail,
            },
            status_code=exc.status_code,
        )

    return templates.TemplateResponse(
        request=request,
        name="books/edit.html",
        context={
            "title": "Editar libro",
            "book": book,
            "error": None,
        },
    )


@router.post("/books/{book_id}/edit", response_class=HTMLResponse)
async def edit_book_action(
    book_id: str,
    request: Request,
    title: str = Form(...),
    isbn: str = Form(...),
    author: str = Form(...),
    publication_year: int = Form(...),
    publisher: str | None = Form(None),
    description: str | None = Form(None),
    total_copies: int = Form(...),
    available_copies: int = Form(...),
    service: BookService = Depends(get_book_service),
):
    form_data = {
        "id": book_id,
        "title": title,
        "isbn": isbn,
        "author": author,
        "publication_year": publication_year,
        "publisher": publisher,
        "description": description,
        "total_copies": total_copies,
        "available_copies": available_copies,
    }

    try:
        book_update = BookUpdate(
            title=title,
            isbn=isbn,
            author=author,
            publication_year=publication_year,
            publisher=publisher,
            description=description,
            total_copies=total_copies,
            available_copies=available_copies,
        )
        await service.update_book(book_id, book_update)
    except HTTPException as exc:
        return templates.TemplateResponse(
            request=request,
            name="books/edit.html",
            context={
                "title": "Editar libro",
                "book": form_data,
                "error": exc.detail,
            },
            status_code=exc.status_code,
        )
    except Exception:
        return templates.TemplateResponse(
            request=request,
            name="books/edit.html",
            context={
                "title": "Editar libro",
                "book": form_data,
                "error": "No se ha podido actualizar el libro",
            },
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return RedirectResponse(
        url="/books",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.post("/books/{book_id}/delete")
async def delete_book_action(
    book_id: str,
    service: BookService = Depends(get_book_service),
):
    try:
        await service.delete_book(book_id)
    except HTTPException:
        pass

    return RedirectResponse(
        url="/books",
        status_code=status.HTTP_303_SEE_OTHER,
    )
