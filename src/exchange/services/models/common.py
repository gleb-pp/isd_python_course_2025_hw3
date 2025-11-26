from pydantic import BaseModel, Field


class Success(BaseModel):
    """Indicates whether an operation was successful."""

    success: bool = Field(default=True)
