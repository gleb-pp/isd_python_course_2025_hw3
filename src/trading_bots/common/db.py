from common.db import DB
from trading_bots.common.infrastructure.db_models.base import Base

db = DB(5433, "bot_db", Base)
