from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

from app.db.store import get_user_watchlist, get_user_by_email, get_user_by_id
from app.db.chromadb import get_media_collection
from app.services.auth_service import get_optional_current_user, get_current_user
from app.services.tmdb_service import TMDBService
from app.ml.seed_vectors import load_seed_cache
from app.ml.embedder import (
    encode_text,
    cosine_similarity,
    similarity_percentage,
    explain_overlap,
    blend_taste_vectors,
    EMBEDDING_DIM
)

router = APIRouter(prefix="/api/recommend", tags=["Recommendations"])


class MoodSearchRequest(BaseModel):
    query: str = Field(..., min_length=2, description="Natural-language mood/plot search prompt")
    category: Optional[str] = Field("all", description="all | movie | series | anime")
    limit: Optional[int] = Field(12, ge=1, le=50)


class WatchlistOptimizeRequest(BaseModel):
    time_budget_minutes: int = Field(..., ge=15, le=1440, description="Available viewing time in minutes")
    mood_query: Optional[str] = Field("gripping, high quality, entertaining", description="Target vibe or mood")
    category: Optional[str] = Field("all", description="all | movie | series | anime")


class BlendRequest(BaseModel):
    companion_email: Optional[str] = None
    companion_query: Optional[str] = None
    companion_taste_vector: Optional[List[float]] = None
    category: Optional[str] = "all"
    limit: Optional[int] = 10


@router.get("/feed")
async def get_feed(
    category: Optional[str] = Query("all", description="all | movie | series | anime | new-releases"),
    limit: int = Query(12, ge=1, le=50),
    current_user: Optional[Dict[str, Any]] = Depends(get_optional_current_user)
):
    """
    Retrieve personalized homepage rows:
    1. Picked for Your Ride (taste-vector personalized)
    2. Trending Movies, Series & Anime (high engagement)
    3. Hidden Gems (critically acclaimed)
    """
    if category == "new-releases":
        tmdb = TMDBService()
        new_items = await tmdb.get_new_releases(limit=limit * 3)
        return {
            "category": "new-releases",
            "rows": {
                "picked_for_you": new_items[:limit],
                "trending": new_items[:limit],
                "trending_movies": [i for i in new_items if i.get("media_type") == "movie"][:limit],
                "trending_series": [i for i in new_items if i.get("media_type") == "series"][:limit],
                "trending_anime": [i for i in new_items if i.get("media_type") == "anime"][:limit],
                "hidden_gems": [i for i in new_items if i.get("vote_average", 0) >= 7.5][:limit]
            }
        }

    catalog = load_seed_cache()

    # Filter by category if requested
    if category and category != "all":
        filtered_catalog = [item for item in catalog if item.get("media_type") == category]
    else:
        filtered_catalog = catalog

    # 1. "Picked for Your Ride"
    picked_for_you = []
    user_taste = current_user.get("taste_vector") if current_user else None

    if user_taste and len(user_taste) == EMBEDDING_DIM:
        # Score each catalog item via cosine similarity to user taste vector
        scored_items = []
        for item in filtered_catalog:
            item_doc = f"{item.get('title')}. {item.get('overview')} {', '.join(item.get('genres', []))}"
            vec = encode_text(item_doc)
            sim = cosine_similarity(user_taste, vec)
            pct = similarity_percentage(user_taste, vec)
            scored_items.append({
                **item,
                "match_percentage": pct,
                "similarity_score": sim
            })
        scored_items.sort(key=lambda x: x["similarity_score"], reverse=True)
        picked_for_you = scored_items[:limit]
    else:
        # Default fallback for new/uncalibrated users: Top-rated picks
        sorted_top = sorted(filtered_catalog, key=lambda x: x.get("vote_average", 0), reverse=True)
        picked_for_you = [{**item, "match_percentage": 90} for item in sorted_top[:limit]]

    # 2. "Trending" (Sort by vote_count / popularity)
    trending = sorted(filtered_catalog, key=lambda x: x.get("vote_count", 0), reverse=True)[:limit]

    # Category-specific trending rows
    trending_movies = [item for item in catalog if item.get("media_type") == "movie"]
    trending_movies = sorted(trending_movies, key=lambda x: x.get("vote_count", 0), reverse=True)[:limit]

    trending_series = [item for item in catalog if item.get("media_type") == "series"]
    trending_series = sorted(trending_series, key=lambda x: x.get("vote_count", 0), reverse=True)[:limit]

    trending_anime = [item for item in catalog if item.get("media_type") == "anime"]
    trending_anime = sorted(trending_anime, key=lambda x: x.get("vote_count", 0), reverse=True)[:limit]

    # 3. "Hidden Gems" (High rating >= 8.2, lower vote count)
    hidden_gems = [
        item for item in filtered_catalog
        if float(item.get("vote_average", 0)) >= 8.2
    ]
    hidden_gems = sorted(hidden_gems, key=lambda x: x.get("vote_count", 0))[:limit]
    if not hidden_gems:
        hidden_gems = sorted(filtered_catalog, key=lambda x: x.get("vote_average", 0), reverse=True)[:limit]

    return {
        "category": category,
        "rows": {
            "picked_for_you": picked_for_you,
            "trending": trending,
            "trending_movies": trending_movies,
            "trending_series": trending_series,
            "trending_anime": trending_anime,
            "hidden_gems": hidden_gems
        }
    }


@router.post("/mood-search")
async def mood_search(req: MoodSearchRequest):
    """
    Natural-Language Mood Search: Encodes query via sentence-transformers,
    computes cosine match %, and extracts overlapping keyword pills.
    """
    catalog = load_seed_cache()
    query_vec = encode_text(req.query)

    # Filter catalog by category if requested
    if req.category and req.category != "all":
        candidates = [c for c in catalog if c.get("media_type") == req.category]
    else:
        candidates = catalog

    scored_results = []
    for item in candidates:
        item_text = f"{item.get('title')}. {item.get('overview')} {', '.join(item.get('genres', []))}"
        vec = encode_text(item_text)
        sim = cosine_similarity(query_vec, vec)
        pct = similarity_percentage(query_vec, vec)
        overlap_pills = explain_overlap(req.query, item.get("overview", ""), item.get("genres", []))

        scored_results.append({
            **item,
            "match_percentage": pct,
            "similarity_score": round(sim, 3),
            "overlap_keywords": overlap_pills
        })

    # Sort descending by match percentage / similarity
    scored_results.sort(key=lambda x: x["similarity_score"], reverse=True)
    return {
        "query": req.query,
        "category": req.category,
        "results_count": len(scored_results[:req.limit]),
        "results": scored_results[:req.limit]
    }


@router.post("/optimize-watchlist")
async def optimize_watchlist(
    req: WatchlistOptimizeRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    'Plan My Ride' Watchlist Optimizer:
    Filters user watchlist items by time budget (movie runtime or single episode),
    ranks by mood cosine similarity + rating, and schedules a viewing plan.
    """
    watchlist_entries = await get_user_watchlist(current_user["id"])
    if not watchlist_entries:
        raise HTTPException(
            status_code=400,
            detail="Your watchlist is empty. Add titles before planning your ride!"
        )

    catalog = load_seed_cache()
    catalog_map = {item["id"]: item for item in catalog}

    mood_vec = encode_text(req.mood_query or "high quality cinematic entertainment")
    user_taste = current_user.get("taste_vector")

    candidates = []
    for entry in watchlist_entries:
        mid = entry.get("media_id")
        media = catalog_map.get(mid)
        if not media:
            continue

        if req.category and req.category != "all" and media.get("media_type") != req.category:
            continue

        m_type = media.get("media_type", "movie")
        runtime = int(media.get("runtime_minutes", 100))
        # For series/anime, viewing unit is 1 episode (approx 24-50 mins)
        unit_minutes = runtime if m_type == "movie" else min(runtime, 50)

        # Check if item can fit within user's available time
        if unit_minutes <= req.time_budget_minutes:
            item_text = f"{media.get('title')}. {media.get('overview')} {', '.join(media.get('genres', []))}"
            item_vec = encode_text(item_text)

            mood_sim = cosine_similarity(mood_vec, item_vec)
            taste_sim = cosine_similarity(user_taste, item_vec) if user_taste else 0.5
            rating_norm = float(media.get("vote_average", 7.0)) / 10.0

            # Combined multi-objective score
            score = (0.5 * mood_sim) + (0.3 * taste_sim) + (0.2 * rating_norm)

            candidates.append({
                "media": media,
                "status": entry.get("status"),
                "unit_minutes": unit_minutes,
                "episodes_fit": max(1, req.time_budget_minutes // unit_minutes) if m_type != "movie" else 1,
                "score": round(score, 3),
                "match_percentage": similarity_percentage(mood_vec, item_vec)
            })

    candidates.sort(key=lambda x: x["score"], reverse=True)

    # Greedily allocate watch schedule within budget
    allocated = []
    time_remaining = req.time_budget_minutes

    for cand in candidates:
        cost = cand["unit_minutes"]
        if cost <= time_remaining:
            allocated.append(cand)
            time_remaining -= cost

    total_time_used = req.time_budget_minutes - time_remaining
    plan_desc = (
        f"Planned {len(allocated)} title(s) totaling ~{total_time_used} minutes "
        f"within your {req.time_budget_minutes}-minute window."
    )

    return {
        "time_budget_minutes": req.time_budget_minutes,
        "time_used_minutes": total_time_used,
        "schedule_description": plan_desc,
        "ranked_candidates": candidates[:10],
        "suggested_schedule": allocated
    }


@router.post("/blend")
async def blend_ride(
    req: BlendRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Shared Ride (Watch-Together Blend):
    Merges two users' taste vectors and returns joint recommendations.
    """
    user_a_taste = current_user.get("taste_vector")
    if not user_a_taste or len(user_a_taste) != EMBEDDING_DIM:
        user_a_taste = encode_text("cinema movies entertainment")

    user_b_taste = None
    companion_name = "Companion"

    if req.companion_email:
        companion = await get_user_by_email(req.companion_email)
        if companion and companion.get("taste_vector"):
            user_b_taste = companion["taste_vector"]
            companion_name = companion.get("name", "Companion")

    if not user_b_taste and req.companion_query:
        user_b_taste = encode_text(req.companion_query)
        companion_name = f"'{req.companion_query}'"

    if not user_b_taste and req.companion_taste_vector:
        if len(req.companion_taste_vector) == EMBEDDING_DIM:
            user_b_taste = req.companion_taste_vector

    if not user_b_taste:
        # Default companion profile: Neo-noir & psychological
        user_b_taste = encode_text("psychological thriller mystery complex plot")

    blended_vector = blend_taste_vectors(user_a_taste, user_b_taste, 0.5, 0.5)

    catalog = load_seed_cache()
    if req.category and req.category != "all":
        catalog = [item for item in catalog if item.get("media_type") == req.category]

    scored = []
    for item in catalog:
        item_text = f"{item.get('title')}. {item.get('overview')} {', '.join(item.get('genres', []))}"
        vec = encode_text(item_text)
        sim = cosine_similarity(blended_vector, vec)
        pct = similarity_percentage(blended_vector, vec)
        scored.append({
            **item,
            "match_percentage": pct,
            "blend_score": round(sim, 3)
        })

    scored.sort(key=lambda x: x["blend_score"], reverse=True)

    return {
        "rider_a": current_user.get("name"),
        "rider_b": companion_name,
        "recommendations": scored[:req.limit or 10]
    }
