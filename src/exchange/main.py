import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from exchange.db import db
from exchange.kafka import start_kafka
from exchange.presentation.tickers import router as tickers_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()],
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Create database tables on application startup."""
    db.create_tables()
    start_kafka()
    logger.info("Exchange started successfully")
    yield


app = FastAPI(title="Биржа", version="1.0", lifespan=lifespan)
app.include_router(tickers_router)
