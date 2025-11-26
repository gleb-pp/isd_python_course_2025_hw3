from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

import src.exchange.presentation.tickers
from src.exchange.db import create_tables

app = FastAPI(
    title="Биржа",
    version="1.0",
)
app.include_router(src.exchange.presentation.tickers.router)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Create database tables on application startup."""
    create_tables()
    yield
