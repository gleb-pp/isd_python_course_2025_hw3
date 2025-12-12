from common.db import DB
from exchange.infrastructure.db_models.base import Base
from exchange.settings.db import db_settings

db = DB(db_settings.port, db_settings.name, Base)
