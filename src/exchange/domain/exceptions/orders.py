class OrderError(Exception):
    """Base exception for order-related errors."""


class OrderNotFoundError(OrderError):
    """Exception raised when the order is not found."""

    def __init__(self, order_id: int, bot_id: int) -> None:
        super().__init__(
            f"Order with id '{order_id}' from bot '{bot_id}' is not found."
        )
