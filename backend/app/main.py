from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from app.routers.auth import router as auth_router
from app.core.database import get_db


app = FastAPI(
    title="WAYFINDER AI API",
    description="Intelligent AI-powered travel companion",
    version="1.0.0"
)

app.include_router(auth_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return{
        "message": "Welcome to WAYFINDER AI!",
        "status": "Running"
    }

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "application": "WAYFINDER AI",
            "database": "connected"
        }

    except Exception:
        return {
            "status": "unhealthy",
            "application": "WAYFINDER AI",
            "database": "disconnected"
        }