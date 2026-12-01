import re
import uuid
from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Query, Path, Depends
from pydantic import BaseModel, Field

from app.db.store import (
    get_media_reviews,
    insert_review,
    get_media_discussions,
    insert_discussion,
    update_user
)
from app.services.auth_service import get_current_user
from app.ml.nlp_analyzer import detect_spoiler, analyze_aspects
from app.ml.embedder import encode_media, update_taste_vector
from app.ml.seed_vectors import load_seed_cache

router = APIRouter(prefix="/api/community", tags=["Community & Reviews"])


class ReviewCreateRequest(BaseModel):
    rating: int = Field(..., ge=1, le=10, description="Rating from 1 to 10")
    review_text: str = Field(..., min_length=3, description="Review feedback")


class DiscussionCreateRequest(BaseModel):
    title: str = Field(..., min_length=3)
    content: str = Field(..., min_length=3)
    season_episode: Optional[str] = Field("S01E01", description="e.g. S01E01, S02E05")
    parent_id: Optional[str] = Field(None, description="Parent discussion ID for nested replies")


def parse_episode_code(code: str) -> tuple[int, int]:
    """Parse 'S01E04' into (season, episode) tuple."""
    if not code:
        return (1, 1)
    match = re.search(r"s?(\d+)[ex](\d+)", code.lower())
    if match:
        return (int(match.group(1)), int(match.group(2)))
    return (1, 1)


def is_later_episode(target_ep: str, max_ep: str) -> bool:
    """Return True if target_ep is strictly later in progress than max_ep."""
    t_s, t_e = parse_episode_code(target_ep)
    m_s, m_e = parse_episode_code(max_ep)
    if t_s > m_s:
        return True
    if t_s == m_s and t_e > m_e:
        return True
    return False


@router.get("/{media_id}")
async def get_community_hub(
    media_id: str = Path(..., description="Media ID (e.g. 'series-115036')"),
    max_episode: Optional[str] = Query(None, description="User's watched progress, e.g. 'S01E04'")
):
    """
    Get full community hub for a title:
    - Community Reviews with Aspect Sentiment Breakdown
    - Episode-Tagged Discussions (with progress gating & spoiler shield)
    - Episode Rating & Sentiment Curve Chart points
    """
    catalog = load_seed_cache()
    media_item = next((item for item in catalog if item.get("id") == media_id), None)

    # 1. Fetch Reviews
    reviews = await get_media_reviews(media_id)

    # 2. Fetch Discussions & apply episode progress gating
    discussions = await get_media_discussions(media_id)
    processed_discussions = []

    for d in discussions:
        ep_tag = d.get("season_episode", "S01E01")
        is_gated = False
        gated_warning = None

        if max_episode and is_later_episode(ep_tag, max_episode):
            is_gated = True
            gated_warning = f"⚠️ Contains content from {ep_tag}. You are at {max_episode}."

        processed_discussions.append({
            **d,
            "is_gated": is_gated,
            "gated_warning": gated_warning,
            # If gated, flag as spoiler for blur protection
            "is_spoiler": d.get("is_spoiler", False) or is_gated
        })

    # 3. Aggregate Episode Curve (Ratings vs NLP Discussion Sentiment)
    episode_curve = []
    if media_item and media_item.get("media_type") in ["series", "anime"]:
        seasons = media_item.get("seasons", [])
        base_rating = float(media_item.get("vote_average", 8.0))

        if seasons:
            for s in seasons:
                s_num = s.get("season_number", 1)
                ep_count = s.get("episode_count", 8)
                s_avg = float(s.get("avg_rating", base_rating))

                for ep_num in range(1, min(ep_count + 1, 15)):
                    ep_code = f"S{s_num:02d}E{ep_num:02d}"
                    # Find discussions for this specific episode
                    ep_discs = [d for d in discussions if d.get("season_episode") == ep_code]
                    if ep_discs:
                        avg_sentiment = sum(d.get("sentiment_score", 0.7) for d in ep_discs) / len(ep_discs)
                    else:
                        # Baseline positive sentiment trajectory
                        variation = ((ep_num * 7) % 5) * 0.04
                        avg_sentiment = round(0.70 + variation, 2)

                    # Dynamic rating trajectory
                    ep_rating = round(s_avg + ((ep_num % 3) - 1) * 0.2, 1)

                    episode_curve.append({
                        "season_number": s_num,
                        "episode_number": ep_num,
                        "episode_code": ep_code,
                        "community_rating": ep_rating,
                        "sentiment_score": round(avg_sentiment, 2),
                        "discussion_count": len(ep_discs)
                    })
        else:
            # Fallback 8 episodes for series/anime without detailed seasons
            for ep_num in range(1, 9):
                ep_code = f"S01E{ep_num:02d}"
                episode_curve.append({
                    "season_number": 1,
                    "episode_number": ep_num,
                    "episode_code": ep_code,
                    "community_rating": round(base_rating + (ep_num % 3) * 0.2, 1),
                    "sentiment_score": round(0.75 + (ep_num % 2) * 0.1, 2),
                    "discussion_count": 1
                })

    return {
        "media_id": media_id,
        "max_episode_filter": max_episode,
        "reviews": reviews,
        "discussions": processed_discussions,
        "episode_curve": episode_curve
    }


@router.post("/{media_id}/reviews")
async def create_review(
    media_id: str,
    req: ReviewCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Submit a review:
    1. Runs AI Spoiler Shield detection.
    2. Computes Aspect Sentiment breakdown (Story, Acting, Visuals, Pacing).
    3. Triggers Dynamic Taste Learning if rating >= 8 (shifts taste vector).
    """
    catalog = load_seed_cache()
    media_item = next((item for item in catalog if item.get("id") == media_id), None)
    if not media_item:
        raise HTTPException(status_code=404, detail="Media item not found in catalog.")

    # 1. AI Spoiler Shield Detection
    spoiler_result = detect_spoiler(req.review_text)

    # 2. Aspect-Based Sentiment Analysis
    aspect_scores = analyze_aspects(req.review_text)

    # 3. Dynamic Taste Learning (for ratings >= 8 / 10)
    taste_updated = False
    if req.rating >= 8:
        media_vec = encode_media(
            media_item.get("title", ""),
            media_item.get("overview", ""),
            media_item.get("genres", []),
            media_item.get("media_type", "movie")
        )
        current_taste = current_user.get("taste_vector", [])
        updated_taste = update_taste_vector(current_taste, media_vec, learning_rate=0.15)
        await update_user(current_user["id"], {"taste_vector": updated_taste})
        taste_updated = True

    review_doc = {
        "id": f"rev-{uuid.uuid4().hex[:12]}",
        "user_id": current_user["id"],
        "user_name": current_user.get("name", "Rider"),
        "media_id": media_id,
        "rating": req.rating,
        "review_text": req.review_text,
        "is_spoiler": spoiler_result["is_spoiler"],
        "spoiler_confidence": spoiler_result["confidence"],
        "flagged_keywords": spoiler_result["flagged_keywords"],
        "aspect_sentiments": aspect_scores,
        "created_at": datetime.utcnow().isoformat()
    }

    await insert_review(review_doc)

    return {
        "message": "Review submitted successfully.",
        "review": review_doc,
        "dynamic_taste_updated": taste_updated
    }


@router.post("/{media_id}/discussions")
async def create_discussion_thread(
    media_id: str,
    req: DiscussionCreateRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Create an episode-tagged discussion thread with automatic spoiler checking."""
    # Check spoiler markers in content
    spoiler_check = detect_spoiler(req.content)

    # Approximate sentiment polarity
    aspects = analyze_aspects(req.content)
    sentiment_val = aspects.get("story", 0.70)

    discussion_doc = {
        "id": f"disc-{uuid.uuid4().hex[:12]}",
        "media_id": media_id,
        "user_id": current_user["id"],
        "user_name": current_user.get("name", "Rider"),
        "season_episode": req.season_episode or "S01E01",
        "title": req.title,
        "content": req.content,
        "parent_id": req.parent_id,
        "is_spoiler": spoiler_check["is_spoiler"],
        "sentiment_score": round(sentiment_val, 2),
        "created_at": datetime.utcnow().isoformat()
    }

    await insert_discussion(discussion_doc)

    return {
        "message": "Discussion thread posted.",
        "discussion": discussion_doc
    }
