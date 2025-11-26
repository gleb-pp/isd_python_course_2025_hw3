from datetime import datetime, UTC
from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column


class BusinessModel:
    """The set of attributes for the business model."""

    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(UTC),
        server_default=func.current_timestamp(),
        comment="Дата создания записи"
    )
    id_deleted: Mapped[bool] = mapped_column(
        default=False,
        server_default=func.false(),
        comment="Признак удаления записи"
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        default=None,
        nullable=True,
        comment="Дата удаления записи"
    )
