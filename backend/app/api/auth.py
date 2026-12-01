from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uuid
from datetime import datetime

from app.db.store import (
    get_user_by_email,
    get_user_by_id,
    insert_user,
    init_demo_passenger,
    DEMO_USER_EMAIL,
    DEMO_USER_ID
)
from app.services.auth_service import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    email: str
    password: str
    name: Optional[str] = None
    username: Optional[str] = None


class LoginRequest(BaseModel):
    email: Optional[str] = None
    username: Optional[str] = None
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


def serialize_user(user_doc: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure user document is clean and JSON-serializable for Pydantic."""
    safe = {}
    for k, v in user_doc.items():
        if k == "hashed_password":
            continue
        if k == "_id":
            safe["_id"] = str(v)
        else:
            safe[k] = v
    if "id" not in safe and "_id" in safe:
        safe["id"] = safe["_id"]
    return safe


@router.post("/register", response_model=AuthResponse)
async def register(req: RegisterRequest):
    """Register a new rider profile."""
    target_email = req.email.strip()
    existing = await get_user_by_email(target_email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists."
        )

    user_id = f"usr-{uuid.uuid4().hex[:12]}"
    hashed_pwd = hash_password(req.password)
    user_name = req.name or req.username or (target_email.split("@")[0] if "@" in target_email else "Passenger")
    
    user_doc = {
        "id": user_id,
        "email": target_email,
        "name": user_name,
        "hashed_password": hashed_pwd,
        "avatar_url": "/avatars/default-rider.png",
        "is_demo": False,
        "onboarding_completed": False,
        "taste_vector": [],
        "created_at": datetime.utcnow().isoformat()
    }

    saved = await insert_user(dict(user_doc))
    token = create_access_token({"sub": user_id, "email": target_email})

    safe_user = serialize_user(saved or user_doc)
    return AuthResponse(access_token=token, user=safe_user)


@router.post("/login", response_model=AuthResponse)
async def login(req: LoginRequest):
    """Log in with existing rider credentials."""
    identifier = (req.email or req.username or "").strip()
    if not identifier:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email or username is required."
        )

    user = await get_user_by_email(identifier)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    if not verify_password(req.password, user.get("hashed_password", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password."
        )

    token = create_access_token({"sub": user["id"], "email": user["email"]})
    safe_user = serialize_user(user)
    return AuthResponse(access_token=token, user=safe_user)


@router.post("/demo-login", response_model=AuthResponse)
async def demo_login():
    """1-Click Demo Ride: Authenticate instantly as calibrated Demo Passenger."""
    await init_demo_passenger()
    demo_user = await get_user_by_email(DEMO_USER_EMAIL)
    if not demo_user:
        raise HTTPException(status_code=500, detail="Demo user initialization failed.")

    token = create_access_token({"sub": demo_user["id"], "email": demo_user["email"]})
    safe_user = serialize_user(demo_user)
    return AuthResponse(access_token=token, user=safe_user)


@router.get("/me")
async def get_my_profile(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Retrieve current authenticated user profile."""
    fresh = await get_user_by_id(current_user["id"])
    return serialize_user(fresh or current_user)
