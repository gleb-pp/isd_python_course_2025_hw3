from common.db import DB
from trading_bots.common.infrastructure.db_models.base import Base
from trading_bots.common.settings.db import db_settings

db = DB(db_settings.port, db_settings.name, Base)
