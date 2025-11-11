from enum import Enum

from common_canvas_next.models import (
    CanvasPayload,
    CanvasRefreshViewPayload,
    EngagementRefreshViewsPayload,
)
from pydantic import BaseModel, ConfigDict, TypeAdapter


class Model(BaseModel):
    model_config = ConfigDict(
        use_enum_values=True,
        populate_by_name=True,
    )


class CreateCanvasPayload(CanvasPayload):
    request_id: int
    dc_user_id: int
    notification_id: int


class RebuildCanvasPayload(CanvasPayload):
    request_id: int
    dc_user_id: int
    notification_id: int
    rebuild: bool = True


class RefreshCanvasViewPayload(CanvasRefreshViewPayload):
    request_id: int
    dc_user_id: int
    notification_id: int

class RefreshEngagementViewsPayload(EngagementRefreshViewsPayload):
    request_id: int
    dc_user_id: int
    notification_id: int

class CleanupCanvasPayload(Model):
    canvas_id: int


class CanvasMemberRow(Model):
    user_id: int
    dc_engagement_id: int
    canvas_id: int
    is_owner: bool


CanvasMemberRows = TypeAdapter(list[CanvasMemberRow])


class UiEnum(str, Enum):
    canvas_actions = "canvas-actions"

    def __str__(self) -> str:
        return str.__str__(self)
