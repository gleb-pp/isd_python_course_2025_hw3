from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class DB:
    """Class for creating db connections."""

    def __init__(self, port: int, db_name: str, base: type[DeclarativeBase]) -> None:
        self.engine = create_engine(
            f"postgresql://postgres:postgres@localhost:{port}/{db_name}", echo=True
        )
        self.SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )
        self.base = base

    def create_tables(self) -> None:
        """Create database tables based on the defined models."""
        self.base.metadata.create_all(bind=self.engine)

    def get_db(self) -> Generator[Session, None, None]:
        """Session generator for database operations."""
        db = self.SessionLocal()
        try:
            yield db
        finally:
            db.close()
