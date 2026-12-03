from contextlib import asynccontextmanager
import time

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from dependencies.db import engine
from routers import books


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        yield
    finally:
        await engine.dispose()

app = FastAPI(lifespan=lifespan)

@app.middleware("http")
async def log_request(request: Request, call_next):
    start_time = time.time()

    client_ip = request.client.host
    method = request.method
    url = str(request.url)

    print(f"[{method}] {url} — от {client_ip}")

    response = await call_next(request)

    duration = time.time() - start_time
    print(f"Обработан за {duration:.3f} сек")

    return response

app.include_router(books.router)

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Ошибка валидации",
            "details": exc.errors()
        }
    )
