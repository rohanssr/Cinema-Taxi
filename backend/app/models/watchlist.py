from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class WatchlistCreate(BaseModel):
    media_id: str
    status: str = Field("want_to_watch", description="want_to_watch | watching | watched")
    progress_season: Optional[int] = 1
    progress_episode: Optional[int] = 1


class PlanMyRideRequest(BaseModel):
    time_budget_minutes: int = Field(..., ge=15, le=1440)
    mood_query: Optional[str] = "gripping, high-quality, entertaining"
    preferred_category: Optional[str] = "all"  # all | movie | series | anime


class PlanMyRideResponse(BaseModel):
    recommended_items: List[dict]
    total_estimated_minutes: int
    schedule_description: str
