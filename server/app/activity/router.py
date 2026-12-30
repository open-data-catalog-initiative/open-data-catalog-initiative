from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    Query,
    Response,
    status,
)

from app.activity import service
from app.activity.model import OdciActivity
from app.activity.schemas import (
    OdciActivityFeedResponse,
    OdciActivityResponse,
    OdciActivityWrite,
    OdciFeedEventType,
    OdciRecentActivityResponse,
)
from app.core.dependencies import DatabaseSession, get_current_user
from app.users.model import User

router = APIRouter()


@router.post(
    "/odci-activities",
    response_model=OdciActivityResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_odci_activity(
    data: OdciActivityWrite,
    db: DatabaseSession,
    current_user: Annotated[User, Depends(get_current_user)],
) -> OdciActivity:
    return service.create_odci_activity(data, db, current_user)


@router.get("/odci-activities", response_model=list[OdciActivityResponse])
def list_odci_activities(
    db: DatabaseSession,
    current_user: Annotated[User, Depends(get_current_user)],
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=1000)] = 100,
) -> list[OdciActivity]:
    return service.list_odci_activities(db, current_user, offset, limit)


@router.get(
    "/odci-activities/recent",
    response_model=list[OdciRecentActivityResponse],
)
def list_recent_odci_activities(
    db: DatabaseSession,
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[OdciRecentActivityResponse]:
    return service.list_recent_odci_activities(db, current_user)


@router.get(
    "/odci-activities/feed",
    response_model=OdciActivityFeedResponse,
)
def list_odci_activity_feed(
    db: DatabaseSession,
    current_user: Annotated[User, Depends(get_current_user)],
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    days: Annotated[
        int | None,
        Query(ge=0, le=365, description="Use 0 to include activity from all time."),
    ] = 30,
    event_type: OdciFeedEventType | None = None,
    search: Annotated[str, Query(max_length=200)] = "",
) -> OdciActivityFeedResponse:
    return service.list_odci_activity_feed(
        db,
        current_user,
        offset=offset,
        limit=limit,
        days=days,
        event_type=event_type,
        search=search,
    )


@router.get(
    "/odci-activities/{activity_id}",
    response_model=OdciActivityResponse,
)
def read_odci_activity(
    activity_id: int,
    db: DatabaseSession,
    current_user: Annotated[User, Depends(get_current_user)],
) -> OdciActivity:
    return service.read_odci_activity(activity_id, db, current_user)


@router.put(
    "/odci-activities/{activity_id}",
    response_model=OdciActivityResponse,
)
def update_odci_activity(
    activity_id: int,
    data: OdciActivityWrite,
    db: DatabaseSession,
    current_user: Annotated[User, Depends(get_current_user)],
) -> OdciActivity:
    return service.update_odci_activity(activity_id, data, db, current_user)


@router.delete("/odci-activities/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_odci_activity(
    activity_id: int,
    db: DatabaseSession,
    current_user: Annotated[User, Depends(get_current_user)],
) -> Response:
    service.delete_odci_activity(activity_id, db, current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
