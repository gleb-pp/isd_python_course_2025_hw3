import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from threading import Thread

from fastapi import FastAPI

from exchange.db import db
from exchange.presentation.tickers import router as tickers_router

from .di import container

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
    consumer = container.create_order_consumer()
    consumer_thread = Thread(
        target=consumer.start_consuming, name="kafka_consumer", daemon=True
    )
    consumer_thread.start()
    logger.info("Exchange started successfully")
    yield


app = FastAPI(title="Биржа", version="1.0", lifespan=lifespan)
app.include_router(tickers_router)
