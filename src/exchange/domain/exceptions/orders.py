class OrderError(Exception):
    """Base exception for order-related errors."""


class OrderNotFoundError(OrderError):
    """Exception raised when the order is not found."""

    def __init__(self, ticker_name: str, bot_id: int) -> None:
        super().__init__(f"Order for '{ticker_name}' from bot '{bot_id}' is not found.")
