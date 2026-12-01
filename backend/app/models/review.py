from pydantic import BaseModel, Field
from typing import Optional, Dict


class AspectSentiments(BaseModel):
    story: float = Field(0.7, ge=0.0, le=1.0)
    acting: float = Field(0.7, ge=0.0, le=1.0)
    cinematography: float = Field(0.7, ge=0.0, le=1.0)
    pacing: float = Field(0.7, ge=0.0, le=1.0)


class ReviewCreate(BaseModel):
    media_id: str
    rating: int = Field(..., ge=1, le=10)
    review_text: str = Field(..., min_length=3)


class ReviewResponse(BaseModel):
    id: str
    user_id: str
    user_name: str
    media_id: str
    rating: int
    review_text: str
    is_spoiler: bool = False
    spoiler_confidence: float = 0.0
    aspect_sentiments: AspectSentiments
    created_at: str
