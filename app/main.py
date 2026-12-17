
import os
import time
from contextlib import asynccontextmanager

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI
from pydantic import BaseModel, Field


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://appuser:apppassword@db:5432/recruitment"
)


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
    lifespan=lifespan
)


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
    return {"version": "ci-cd-demo-1"}

@app.get("/vacancies")
def get_vacancies():
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        vacancies = conn.execute(
            "SELECT id, title FROM vacancies ORDER BY id"
        ).fetchall()

    return {"vacancies": vacancies}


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

    return new_vacancy
