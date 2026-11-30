from collections.abc import Generator
from sqlalchemy.orm import Session
from backend.db.session import SessionLocal

def get_db()-> Generator[Session, None, None]:
    """Dependency to get a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()