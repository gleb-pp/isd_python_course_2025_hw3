from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import src.app.domain.exceptions.events as event_errors
import src.app.domain.exceptions.users as user_errors
from src.app.auth import get_current_user
from src.app.db import get_db
from src.app.services.events import EventService
from src.app.services.models.common import Success
from src.app.services.models.events import EventBase, EventID, EventInfo

router = APIRouter(
    prefix="/tickers",
    tags=["Tickers"],
)


@router.post("/")
async def create_ticker(
    event_base: EventBase,
    db: Annotated[Session, Depends(get_db)],
    user_email: Annotated[str, Depends(get_current_user)],
) -> EventID:
    """Create the event with provided title and description.

    Title must contain from 3 to 80 symbols.

    Description parameter is optional.
    If provided, it must contain from 3 to 1000 symbols.

    Location must contain from 3 to 200 symbols, it can be an online link or an address.

    Max number of participants is optional. If provided, it must be greater than 0.
    """
    service = EventService(db)
    try:
        return service.create_event(event_base, user_email)
    except user_errors.UserNotFoundError as e:
        raise HTTPException(status_code=401, detail=str(e)) from e
    except event_errors.EventNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
