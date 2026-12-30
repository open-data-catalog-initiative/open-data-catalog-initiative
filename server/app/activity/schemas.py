from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

OdciActivityEventType = Literal["view", "open", "favorite", "search_click"]
OdciFeedEventType = Literal[OdciActivityEventType, "update", "delete"]
OdciActivityEntityType = Literal[
    "data_product", "business_term", "domain", "glossary", "use_case"
]


class OdciActivityWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: int = Field(gt=0)
    entity_type: OdciActivityEntityType
    entity_id: int = Field(gt=0)
    event_type: Literal["view"] = "view"


class OdciActivityResponse(OdciActivityWrite):
    model_config = ConfigDict(from_attributes=True, extra="forbid")

    id: int
    event_type: OdciActivityEventType = Field()
    timestamp: datetime


class OdciRecentActivityResponse(OdciActivityResponse):
    entity_name: str | None
    glossary_id: int | None


class OdciActivitySummary(BaseModel):
    views: int
    opens: int
    favorites: int
    search_clicks: int


class OdciActivityFeedItem(BaseModel):
    """A personal interaction or a minimal catalogue change receipt."""

    id: int
    user_id: int
    entity_type: OdciActivityEntityType
    entity_id: int
    event_type: OdciFeedEventType
    timestamp: datetime
    entity_name: str | None
    glossary_id: int | None


class OdciActivityFeedResponse(BaseModel):
    items: list[OdciActivityFeedItem]
    total: int
    summary: OdciActivitySummary
