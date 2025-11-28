from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from exchange.db import db
from exchange.kafka import start_kafka
from exchange.presentation.tickers import router as tickers_router


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Create database tables on application startup."""
    db.create_tables()
    start_kafka()
    yield


app = FastAPI(title="Биржа", version="1.0", lifespan=lifespan)
app.include_router(tickers_router)
