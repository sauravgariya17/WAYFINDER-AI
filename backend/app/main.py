import logging

from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.routers.admin import router as admin_router
from app.routers.ai import router as ai_router
from app.routers.auth import router as auth_router
from app.routers.budget import router as budget_router
from app.routers.cities import router as cities_router
from app.routers.collaboration import router as collab_router
from app.routers.countries import router as countries_router
from app.routers.destinations import router as destinations_router
from app.routers.explore import router as explore_router
from app.routers.journal import router as journal_router
from app.routers.social import router as social_router
from app.routers.states import router as states_router
from app.routers.trips import router as trips_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("wayfinder")

app = FastAPI(
    title="WAYFINDER AI API",
    description="Intelligent AI-powered travel planning and management companion",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(
        dict.fromkeys((*settings.cors_origin_list, "https://wayfinder-ai-theta.vercel.app"))
    ),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.exception("Database error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "A database error occurred. Please try again later."},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred."},
    )


app.include_router(auth_router)
app.include_router(countries_router)
app.include_router(states_router)
app.include_router(cities_router)
app.include_router(destinations_router)
app.include_router(trips_router)
app.include_router(budget_router)
app.include_router(ai_router)
app.include_router(explore_router)
app.include_router(social_router)
app.include_router(collab_router)
app.include_router(journal_router)
app.include_router(admin_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to WAYFINDER AI!",
        "status": "Running",
        "version": "1.0.0",
    }


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "application": "WAYFINDER AI",
            "database": "connected",
        }
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "status": "unhealthy",
                "application": "WAYFINDER AI",
                "database": "disconnected",
            },
        )
