from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class MediaBase(BaseModel):
    tmdb_id: int
    media_type: str = Field(..., description="movie | series | anime")
    title: str
    overview: str
    genres: List[str] = []
    release_date: Optional[str] = None
    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None
    vote_average: float = 0.0
    vote_count: int = 0
    runtime_minutes: int = 0
    trailer_youtube_key: Optional[str] = None


class MediaItem(MediaBase):
    id: str
    cast: List[Dict[str, Any]] = []
    seasons: Optional[List[Dict[str, Any]]] = None
    has_embedding: bool = False
