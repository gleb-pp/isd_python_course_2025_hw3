from datetime import UTC, datetime

from sqlalchemy import false, func
from sqlalchemy.orm import Mapped, mapped_column


class BusinessModel:
    """The set of attributes for the business model."""

    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(UTC),
        server_default=func.current_timestamp(),
        comment="Дата создания записи",
    )
