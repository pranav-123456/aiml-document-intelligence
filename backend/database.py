"""
Database setup and session management.

This module configures SQLAlchemy for the application, providing:
- Database engine creation
- Session management
- Base model class for ORM models
- Database initialization
"""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base
from config import settings

# Create SQLAlchemy engine
# For SQLite, we enable foreign key constraints and set check_same_thread to False
# to allow FastAPI's async operations
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
    echo=settings.environment == "development"  # Log SQL queries in development
)

# Enable foreign key constraints for SQLite
# SQLite doesn't enforce foreign keys by default, so we enable them manually
if "sqlite" in settings.database_url:
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Session factory
# Each request will get its own database session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for ORM models
# All database models will inherit from this
Base = declarative_base()


def get_db():
    """
    Dependency function to get database session.
    
    This is used as a FastAPI dependency to inject database sessions
    into route handlers. The session is automatically closed after the request.
    
    Usage:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize the database by creating all tables.
    
    This creates all tables defined in models that inherit from Base.
    Should be called on application startup.
    
    In a production application, you would use Alembic migrations instead
    of creating tables directly. For this learning project, direct creation
    is simpler and sufficient.
    """
    # Import all models here so they are registered with Base
    # This ensures tables are created when init_db() is called
    from models import document, chunk  # noqa: F401
    
    Base.metadata.create_all(bind=engine)
