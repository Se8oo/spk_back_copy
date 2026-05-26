from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError

import app.clubs.models
import app.notifications.models
import app.papers.models
import app.reviews.models
import app.statements.models
import app.users.models
from app.clubs.seed import seed_student_clubs
from app.db import SessionLocal
from app.papers.router import router as papers_router
from app.pdf.router import router as pdf_router
from app.reviews.router import router as reviews_router
from app.statements.router import router as statements_router
from app.users.router import router as users_router
from app.clubs.router import router as clubs_router
from app.notifications.router import router as notifications_router
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware
from app.config import settings

tags_metadata = [
    {
        "name": "System",
        "description": "Endpointy",
    },
]


app = FastAPI(
    title="SPK Backend API",
    description="API backendu Strony Prace Kół.",
    version="1.0.0",
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url="/redoc",
)

if not settings.DEBUG:
    app.add_middleware(HTTPSRedirectMiddleware)
app.add_middleware(ProxyHeadersMiddleware, trusted_hosts=["*"])

default_origins = ["localhost:5173", "http://localhost:5173", "https://localhost:5173"]
cors_origins = [
    origin.strip() for origin in settings.CORS_ORIGINS.split(",") if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=cors_origins or default_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(papers_router)
app.include_router(reviews_router)
app.include_router(statements_router)
app.include_router(pdf_router)
app.include_router(users_router)
app.include_router(clubs_router)
app.include_router(notifications_router)


@app.on_event("startup")
def sync_student_clubs() -> None:
    db = SessionLocal()
    try:
        seed_student_clubs(db)
    except SQLAlchemyError:
        db.rollback()
        raise
    finally:
        db.close()


class HealthResponse(BaseModel):
    status: str


@app.get(
    "/",
    tags=["System"],
    summary="Status API",
    description="Prosty endpoint sprawdzający czy API działa.",
    response_model=HealthResponse,
)
def read_root() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get(
    "/health",
    tags=["System"],
    summary="Healthcheck",
    description="Endpoint do sprawdzenia backendu.",
    response_model=HealthResponse,
)
def healthcheck() -> HealthResponse:
    return HealthResponse(
        status="Jeżeli to widzisz to masz wolne z Backendem, zajmij się teraz frontem"
    )
