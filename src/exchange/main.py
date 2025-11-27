from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

import exchange.presentation.tickers
from exchange.db import create_tables
from exchange.kafka import start_kafka


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Create database tables on application startup."""
    create_tables()
    start_kafka()
    yield


app = FastAPI(title="Биржа", version="1.0", lifespan=lifespan)

app.include_router(exchange.presentation.tickers.router)
