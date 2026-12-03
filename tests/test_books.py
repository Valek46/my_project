import pytest
from sqlalchemy import text

pytestmark = pytest.mark.anyio


@pytest.mark.parametrize(
    ("optional_fields", "year", "description"),
    [
        ({"year": 2000, "description": "Описание"}, 2000, "Описание"),
        ({}, None, "Нет описания"),
        ({"year": None, "description": None}, None, None),
    ],
)
async def test_create_book_persists_in_postgres(client, postgres_engine, optional_fields, year, description):
    payload = {"title": "Учебная книга", "author": "Автор", **optional_fields}

    response = await client.post("/books/", json=payload)

    assert response.status_code == 200
    book = response.json()
    async with postgres_engine.begin() as connection:
        result = await connection.execute(
            text("SELECT id, title, author, year, description FROM books WHERE id = :id"),
            {"id": book["id"]},
        )
        saved = result.mappings().one()
        await connection.execute(text("DELETE FROM books WHERE id = :id"), {"id": book["id"]})

    assert isinstance(book["id"], int) and book["id"] > 0
    assert book == {
        "id": book["id"],
        "title": payload["title"],
        "author": payload["author"],
        "year": year,
        "description": description,
    }
    assert dict(saved) == book


@pytest.mark.parametrize(
    ("payload", "field"),
    [
        ({"title": "Книга"}, "author"),
        ({"title": "", "author": "Автор"}, "title"),
        ({"title": "Книга", "author": "Автор", "year": 1449}, "year"),
    ],
)
async def test_create_book_rejects_invalid_input(client, payload, field):
    response = await client.post("/books/", json=payload)

    assert response.status_code == 422
    assert response.json()["error"] == "Ошибка валидации"
    assert response.json()["details"][0]["loc"] == ["body", field]
