from common.db import DB
from sma_bot.infrastructure.db_models.base import Base

db = DB(5433, "sma_bot_db", Base)
