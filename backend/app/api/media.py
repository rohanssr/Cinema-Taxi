import re
from fastapi import APIRouter, HTTPException, Query, Path
from typing import List, Optional, Dict, Any

from app.services.tmdb_service import TMDBService, build_provider_watch_url
from app.ml.seed_vectors import load_seed_cache

router = APIRouter(prefix="/api/media", tags=["Media Catalog"])

tmdb_service = TMDBService()


@router.get("")
async def list_media(
    category: Optional[str] = Query("all", description="all | movie | series | anime | new-releases"),
    genre: Optional[str] = None,
    limit: int = Query(20, ge=1, le=100)
):
    """Browse catalog with format category and genre filters."""
    if category == "new-releases":
        items = await tmdb_service.get_new_releases(limit=limit)
        return {
            "count": len(items),
            "items": items
        }

    catalog = load_seed_cache()

    if category and category != "all":
        catalog = [item for item in catalog if item.get("media_type") == category]

    if genre:
        genre_lower = genre.lower()
        catalog = [
            item for item in catalog
            if any(genre_lower in g.lower() for g in item.get("genres", []))
        ]

    return {
        "count": len(catalog[:limit]),
        "items": catalog[:limit]
    }


@router.get("/new-releases")
async def get_new_releases(
    limit: int = Query(36, ge=1, le=100, description="Maximum items to return")
):
    """
    Retrieve fresh, current-year releases across Movies (theatrical/streaming),
    Series (on the air), and newly aired Anime from TMDB, with seed_cache fallback.
    """
    items = await tmdb_service.get_new_releases(limit=limit)
    return {
        "count": len(items),
        "items": items
    }


@router.get("/{category}/{id}")
async def get_media_detail(
    category: str = Path(..., description="movie | series | anime"),
    id: str = Path(..., description="Media ID (e.g., 'movie-27205' or '27205')")
):
    """
    Retrieve comprehensive details, cast, trailers, and seasons/episodes
    from TMDB API with seamless fallback to seed_cache.json.
    """
    # Parse tmdb numeric id (strip any movie-, series-, anime-, or tv- prefix)
    clean_id = re.sub(r"^(movie|series|anime|tv)-", "", id)
    tmdb_numeric_id = int(clean_id) if clean_id.isdigit() else 0

    # Try TMDB service with seed_cache fallback
    detail = None
    if tmdb_numeric_id > 0:
        detail = await tmdb_service.get_details(tmdb_numeric_id, category)

    # If still not found, check local seed catalog directly by ID
    if not detail:
        catalog = load_seed_cache()
        for item in catalog:
            if item.get("id") == id or str(item.get("tmdb_id")) == clean_id:
                detail = dict(item)
                break

    if not detail:
        raise HTTPException(
            status_code=404,
            detail=f"Media item '{id}' in category '{category}' not found."
        )

    # Ensure seasons data exists for series and anime
    if detail.get("media_type") in ["series", "anime"] and not detail.get("seasons"):
        detail["seasons"] = [
            {
                "season_number": 1,
                "episode_count": 12,
                "episodes": [
                    {
                        "episode_number": ep,
                        "name": f"Episode {ep}",
                        "overview": f"Episode {ep} narrative arc and community discussion.",
                        "vote_average": round(8.0 + (ep % 4) * 0.3, 1)
                    }
                    for ep in range(1, 13)
                ]
            }
        ]

    # Fetch Where to Watch (OTT Streaming Availability)
    effective_tmdb_id = tmdb_numeric_id if tmdb_numeric_id > 0 else (detail.get("tmdb_id") or 0)
    watch_providers = await tmdb_service.get_watch_providers(
        effective_tmdb_id,
        media_type=detail.get("media_type") or category,
        title=detail.get("title", ""),
        genres=detail.get("genres", [])
    )
    if watch_providers and watch_providers.get("flatrate"):
        for prov in watch_providers["flatrate"]:
            if not prov.get("watch_url"):
                prov["watch_url"] = build_provider_watch_url(
                    prov.get("provider_name", ""),
                    detail.get("title", ""),
                    watch_providers.get("link")
                )
    detail["watch_providers"] = watch_providers

    return detail
