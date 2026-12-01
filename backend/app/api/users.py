from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

from app.db.store import (
    get_user_by_id,
    update_user,
    get_user_watchlist,
    upsert_watchlist_item,
    delete_watchlist_item,
    get_user_reviews,
    clean_doc
)
from app.services.auth_service import get_current_user
from app.ml.seed_vectors import load_seed_cache
from app.ml.embedder import encode_media, compute_taste_vector, encode_text

router = APIRouter(prefix="/api/users", tags=["Users & Watchlist"])


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = None
    bio: Optional[str] = None
    favorite_genres: Optional[List[str]] = None
    mood_preferences: Optional[List[str]] = None


class OnboardingRequest(BaseModel):
    selected_media_ids: List[str] = Field(..., min_length=5, max_length=5, description="Exact 5 media IDs to calibrate taste")


class WatchlistUpsertRequest(BaseModel):
    media_id: str
    status: str = Field("want_to_watch", description="want_to_watch | watching | watched")
    progress_season: Optional[int] = 1
    progress_episode: Optional[int] = 1


@router.get("/profile")
async def get_user_profile(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Retrieve full profile with hydrated watchlist, watched history, taste preferences, and reviews."""
    uid = current_user["id"]
    fresh_user = await get_user_by_id(uid)
    user = fresh_user or current_user

    catalog = load_seed_cache()
    catalog_map = {item["id"]: item for item in catalog}

    # Watchlist hydration
    raw_watchlist = await get_user_watchlist(uid)
    hydrated_watchlist = []
    for entry in raw_watchlist:
        mid = entry.get("media_id")
        media = catalog_map.get(mid, {
            "id": mid,
            "title": "Unknown Title",
            "media_type": "movie",
            "poster_path": "",
            "vote_average": 0.0,
            "runtime_minutes": 100,
            "genres": []
        })
        hydrated_watchlist.append({
            **entry,
            "media": media
        })

    watched_history = [w for w in hydrated_watchlist if w.get("status") == "watched"]

    # User reviews with media metadata
    raw_reviews = await get_user_reviews(uid)
    reviews_with_media = []
    for r in raw_reviews:
        mid = r.get("media_id")
        media = catalog_map.get(mid)
        reviews_with_media.append({
            **r,
            "media_title": media.get("title") if media else "Unknown Title",
            "media_poster": media.get("poster_path") if media else "",
            "media_type": media.get("media_type") if media else "movie",
            "media_year": (media.get("release_date") or "")[:4] if media else ""
        })

    return {
        "id": user["id"],
        "name": user.get("name") or "Passenger",
        "username": user.get("username") or user.get("name") or "passenger",
        "email": user.get("email", ""),
        "bio": user.get("bio") or "",
        "avatar_url": user.get("avatar_url") or "",
        "is_demo": user.get("is_demo", False),
        "onboarding_completed": user.get("onboarding_completed", False),
        "favorite_genres": user.get("favorite_genres") or [],
        "mood_preferences": user.get("mood_preferences") or [],
        "watchlist": hydrated_watchlist,
        "watched_history": watched_history,
        "reviews": reviews_with_media,
        "stats": {
            "watchlist_count": len(hydrated_watchlist),
            "watched_count": len(watched_history),
            "reviews_count": len(reviews_with_media)
        }
    }


@router.put("/profile")
async def update_user_profile(
    req: ProfileUpdateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Update profile details, bio, and favorite genres/mood tags, recalculating taste embedding."""
    uid = current_user["id"]
    fresh_user = await get_user_by_id(uid)
    user = fresh_user or current_user

    updates: Dict[str, Any] = {}
    if req.name is not None and req.name.strip():
        updates["name"] = req.name.strip()
    if req.bio is not None:
        updates["bio"] = req.bio.strip()
    if req.favorite_genres is not None:
        updates["favorite_genres"] = req.favorite_genres
    if req.mood_preferences is not None:
        updates["mood_preferences"] = req.mood_preferences

    effective_genres = req.favorite_genres if req.favorite_genres is not None else user.get("favorite_genres", [])
    effective_moods = req.mood_preferences if req.mood_preferences is not None else user.get("mood_preferences", [])
    effective_bio = req.bio if req.bio is not None else user.get("bio", "")

    taste_text = f"{effective_bio} {' '.join(effective_genres)} {' '.join(effective_moods)}".strip()
    if taste_text:
        new_vec = encode_text(taste_text)
        updates["taste_vector"] = new_vec

    if updates:
        await update_user(uid, updates)

    updated_user = dict(user)
    updated_user.update(updates)
    return await get_user_profile(current_user=updated_user)


@router.post("/onboarding")
async def complete_onboarding(
    req: OnboardingRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """5-Pick Vector Calibration: Computes 384-dim taste vector from 5 selected titles."""
    catalog = load_seed_cache()
    catalog_map = {item["id"]: item for item in catalog}

    vectors = []
    for mid in req.selected_media_ids:
        item = catalog_map.get(mid)
        if item:
            vec = encode_media(
                item.get("title", ""),
                item.get("overview", ""),
                item.get("genres", []),
                item.get("media_type", "movie")
            )
            vectors.append(vec)

    if not vectors:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not match selected media items in catalog."
        )

    # Compute normalized centroid
    taste_vector = compute_taste_vector(vectors)

    updates = {
        "taste_vector": taste_vector,
        "onboarding_completed": True
    }
    await update_user(current_user["id"], updates)

    updated_user = current_user.copy()
    updated_user.update(updates)
    safe_user = clean_doc({k: v for k, v in updated_user.items() if k != "hashed_password"})

    return {
        "message": "Taste vector calibrated successfully! Welcome aboard Cinema Taxi.",
        "user": safe_user
    }


@router.get("/watchlist")
async def get_watchlist(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Retrieve the current rider's watchlist populated with media metadata."""
    watchlist_entries = await get_user_watchlist(current_user["id"])
    catalog = load_seed_cache()
    catalog_map = {item["id"]: item for item in catalog}

    populated = []
    for entry in watchlist_entries:
        mid = entry.get("media_id")
        media = catalog_map.get(mid, {
            "id": mid,
            "title": "Unknown Title",
            "media_type": "movie",
            "poster_path": "",
            "vote_average": 0.0,
            "runtime_minutes": 100,
            "genres": []
        })
        populated.append({
            **entry,
            "media": media
        })

    return populated


@router.post("/watchlist")
async def add_to_watchlist(
    req: WatchlistUpsertRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Add or update an item on the rider's watchlist."""
    item = await upsert_watchlist_item(
        user_id=current_user["id"],
        media_id=req.media_id,
        status=req.status,
        progress_season=req.progress_season or 1,
        progress_episode=req.progress_episode or 1
    )
    return {
        "message": "Watchlist updated successfully.",
        "item": item
    }


@router.delete("/watchlist/{media_id}")
async def remove_from_watchlist(
    media_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Remove an item from the rider's watchlist."""
    deleted = await delete_watchlist_item(current_user["id"], media_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Watchlist item not found.")
    return {"message": "Item removed from watchlist."}
