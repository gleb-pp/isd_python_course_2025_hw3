from common.db import DB
from exchange.infrastructure.db_models.base import Base

db = DB(5432, "exchange_db", Base)
