from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class UserBase(BaseModel):
    email: str
    name: str
    is_demo: bool = False


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: str
    password: str


class UserResponse(UserBase):
    id: str
    avatar_url: Optional[str] = None
    onboarding_completed: bool = False
    taste_vector_initialized: bool = False
    created_at: Optional[datetime] = None


class TasteInitRequest(BaseModel):
    selected_media_ids: List[str] = Field(..., min_length=5, max_length=5)
