import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.core.database import Base, get_db
from app.core.rate_limit import ai_rate_limiter, auth_rate_limiter
from app.core.security import create_access_token, hash_password
from app.main import app
from app.models.user import User


@pytest.fixture
def db_session_factory():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
    )
    Base.metadata.create_all(bind=test_engine)
    yield TestingSessionLocal
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def client(db_session_factory):
    auth_rate_limiter.reset()
    ai_rate_limiter.reset()

    def override_get_db():
        db = db_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def admin_headers(db_session_factory):
    db = db_session_factory()
    try:
        admin = User(
            name="Admin User",
            email="admin@wayfinder.test",
            hashed_password=hash_password("AdminPass123"),
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)
        token = create_access_token(admin.id, role="admin")
        return {"Authorization": f"Bearer {token}"}
    finally:
        db.close()


@pytest.fixture
def user_headers(db_session_factory):
    db = db_session_factory()
    try:
        user = User(
            name="Regular Traveler",
            email="traveler@wayfinder.test",
            hashed_password=hash_password("TravelPass123"),
            role="user",
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        token = create_access_token(user.id, role="user")
        return {"Authorization": f"Bearer {token}"}
    finally:
        db.close()
