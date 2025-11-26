class TickerError(Exception):
    """Base exception for ticker-related errors."""


class TickerExistsError(TickerError):
    """Exception raised when the ticker already exists."""

    def __init__(self, name: str) -> None:
        super().__init__(f"Ticker '{name}' already exists.")


class TickerNotFoundError(TickerError):
    """Exception raised when the ticker is not found."""

    def __init__(self, name: str) -> None:
        super().__init__(f"Ticker '{name}' is not found.")
