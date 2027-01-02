from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from backend.app.core.config import get_settings


settings = get_settings()

engine = create_engine(
    settings.database_url,
    pool_size=5,
    max_overflow=10,
    pool_timeout=30,
    pool_recycle=1800,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 5},
    echo=False,
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    with SessionLocal() as session:
        try:
            yield session
        except Exception:
            session.rollback()
            raise


def check_database_connection() -> dict:
    with engine.connect() as connection:
        postgres_version = connection.execute(
            text("SHOW server_version")
        ).scalar_one()

        postgis_version = connection.execute(
            text("SELECT PostGIS_Version()")
        ).scalar_one()

        return {
            "status": "connected",
            "postgresql": postgres_version,
            "postgis": postgis_version,
        }