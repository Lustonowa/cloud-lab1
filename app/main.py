
import os
import time
import json
from fastapi import Request
from contextlib import asynccontextmanager

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.cache import TTLCache

from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://appuser:apppassword@db:5432/recruitment"
)

CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "45"))

cache = TTLCache(ttl_seconds=CACHE_TTL_SECONDS)


@asynccontextmanager
async def lifespan(app: FastAPI):
    for attempt in range(30):
        try:
            with psycopg.connect(DATABASE_URL) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS vacancies (
                        id SERIAL PRIMARY KEY,
                        title VARCHAR(200) NOT NULL,
                        created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                    )
                """)

                conn.execute("""
                    INSERT INTO vacancies (title)
                    SELECT 'Python Developer'
                    WHERE NOT EXISTS (
                        SELECT 1 FROM vacancies
                        WHERE title = 'Python Developer'
                    )
                """)

                conn.execute("""
                    INSERT INTO vacancies (title)
                    SELECT 'System Engineer'
                    WHERE NOT EXISTS (
                        SELECT 1 FROM vacancies
                        WHERE title = 'System Engineer'
                    )
                """)

            break
        except psycopg.OperationalError:
            if attempt == 29:
                raise
            time.sleep(2)

    yield

app = FastAPI(
    title="IT Recruitment API",
    lifespan=lifespan,
    docs_url=None,
    swagger_ui_parameters={
        "defaultModelsExpandDepth": -1
    }
)

@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui():
    html = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} - Swagger UI"
    )

    content = html.body.decode("utf-8")

    content = content.replace(
        "</head>",
        """
        <style>
            .swagger-ui .topbar {
                display: none !important;
            }

            .swagger-ui .information-container .link {
                display: none !important;
            }
        </style>
        </head>
        """
    )

    return HTMLResponse(content=content)

@app.middleware("http")
async def request_metrics_middleware(request: Request, call_next):
    start_time = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response

    finally:
        duration_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        route = request.scope.get("route")
        path = getattr(route, "path", request.url.path)

        print(json.dumps({
            "event": "http_request",
            "method": request.method,
            "path": path,
            "status_code": status_code,
            "duration_ms": duration_ms
        }), flush=True)

class VacancyCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


@app.get("/")
def home():
    return {"message": "IT Recruitment API is working!"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/version")
def version():
    return {"version": "lab2-cache-1"}


@app.get("/vacancies")
def get_vacancies():
    cache_key = "vacancies:list"

    if CACHE_ENABLED:
        cached_vacancies = cache.get(cache_key)
        if cached_vacancies is not None:
            return {"vacancies": cached_vacancies}

    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        rows = conn.execute(
            "SELECT id, title FROM vacancies ORDER BY id"
        ).fetchall()

    vacancies = [dict(row) for row in rows]

    if CACHE_ENABLED:
        cache.set(cache_key, vacancies)

    return {"vacancies": vacancies}


@app.get("/vacancies/{vacancy_id}")
def get_vacancy(vacancy_id: int):
    cache_key = f"vacancy:{vacancy_id}"

    if CACHE_ENABLED:
        cached_vacancy = cache.get(cache_key)
        if cached_vacancy is not None:
            return cached_vacancy

    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        vacancy = conn.execute(
            "SELECT id, title FROM vacancies WHERE id = %s",
            (vacancy_id,)
        ).fetchone()

    if vacancy is None:
        raise HTTPException(status_code=404, detail="Vacancy not found")

    result = dict(vacancy)

    if CACHE_ENABLED:
        cache.set(cache_key, result)

    return result


@app.post("/vacancies", status_code=201)
def create_vacancy(vacancy: VacancyCreate):
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        new_vacancy = conn.execute(
            """
            INSERT INTO vacancies (title)
            VALUES (%s)
            RETURNING id, title
            """,
            (vacancy.title,)
        ).fetchone()

    cache.invalidate()

    return dict(new_vacancy)


@app.get("/cache/stats")
def cache_stats():
    return {
        "enabled": CACHE_ENABLED,
        **cache.stats()
    }
