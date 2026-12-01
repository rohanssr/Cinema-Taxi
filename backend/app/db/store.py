import logging
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
import numpy as np

from app.db.mongodb import get_db
from app.ml.embedder import (
    encode_text,
    encode_media,
    compute_taste_vector,
    EMBEDDING_DIM
)
from app.ml.seed_vectors import load_seed_cache

logger = logging.getLogger("cinema_taxi.store")

# In-Memory Fallback Collections (Active if MongoDB is unavailable)
_mem_users: Dict[str, Dict[str, Any]] = {}
_mem_watchlists: Dict[str, Dict[str, Any]] = {}
_mem_reviews: List[Dict[str, Any]] = []
_mem_discussions: List[Dict[str, Any]] = []

DEMO_USER_EMAIL = "demo@cinemataxi.local"
DEMO_USER_ID = "usr-demo-passenger-001"


def clean_doc(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Clean MongoDB document ensuring ObjectId is converted to string and doc is serializable."""
    if doc is None:
        return None
    d = dict(doc)
    if "_id" in d:
        d["_id"] = str(d["_id"])
    return d


def clean_docs(docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Clean a list of MongoDB documents."""
    return [clean_doc(d) for d in docs if d is not None]


def get_preseeded_demo_taste() -> List[float]:
    """Calculate a rich calibrated taste vector for Demo Passenger."""
    # Demo passenger loves Cyberpunk, Dark Sci-Fi, and Psychological Anime
    v1 = encode_text("Blade Runner 2049 cyberpunk dystopian neo-noir mystery")
    v2 = encode_text("Cyberpunk: Edgerunners action anime technology mercenary outlaw")
    v3 = encode_text("Dark mind-bending time travel mystery generational thriller")
    v4 = encode_text("Death Note supernatural psychological detective duel")
    v5 = encode_text("The Matrix simulated reality cyberpunk artificial intelligence")
    return compute_taste_vector([v1, v2, v3, v4, v5])


async def init_demo_passenger():
    """Ensure Demo Passenger profile, watchlist, reviews, and discussions are pre-seeded."""
    demo_user = await get_user_by_email(DEMO_USER_EMAIL)
    if not demo_user:
        taste_vec = get_preseeded_demo_taste()
        demo_user = {
            "id": DEMO_USER_ID,
            "email": DEMO_USER_EMAIL,
            "name": "Alex 'Noir' Vance",
            "hashed_password": "",  # Demo bypass login
            "avatar_url": "/avatars/demo-passenger.png",
            "is_demo": True,
            "onboarding_completed": True,
            "taste_vector": taste_vec,
            "favorite_genres": ["Cyberpunk", "Dark Sci-Fi", "Psychological Thriller", "Anime"],
            "mood_preferences": ["Mind-Bending", "Neo-Noir", "Dystopian"],
            "bio": "Atmospheric neo-noir enthusiast and speculative cinema explorer.",
            "created_at": datetime.utcnow().isoformat()
        }
        await insert_user(demo_user)
        logger.info("Demo passenger profile created with calibrated taste vector.")

        # Seed sample watchlist items
        catalog = load_seed_cache()
        catalog_map = {item["id"]: item for item in catalog}

        sample_watch_items = [
            {"media_id": "movie-27205", "status": "want_to_watch", "progress_season": 1, "progress_episode": 1},
            {"media_id": "series-115036", "status": "watching", "progress_season": 1, "progress_episode": 4},
            {"media_id": "anime-30984", "status": "watched", "progress_season": 1, "progress_episode": 24},
            {"media_id": "movie-693134", "status": "want_to_watch", "progress_season": 1, "progress_episode": 1},
            {"media_id": "series-1396", "status": "watched", "progress_season": 5, "progress_episode": 16}
        ]

        for w in sample_watch_items:
            await upsert_watchlist_item(DEMO_USER_ID, w["media_id"], w["status"], w["progress_season"], w["progress_episode"])

        # Seed sample reviews
        sample_reviews = [
            {
                "id": str(uuid.uuid4()),
                "user_id": DEMO_USER_ID,
                "user_name": "Alex 'Noir' Vance",
                "media_id": "anime-105248",
                "rating": 10,
                "review_text": "A breathtaking cyberpunk visual masterpiece. Studio Trigger's animation and the emotional soundtrack hit perfection.",
                "is_spoiler": False,
                "spoiler_confidence": 0.05,
                "aspect_sentiments": {"story": 0.95, "acting": 0.90, "cinematography": 0.99, "pacing": 0.92},
                "created_at": "2024-01-15T12:00:00Z"
            },
            {
                "id": str(uuid.uuid4()),
                "user_id": DEMO_USER_ID,
                "user_name": "Alex 'Noir' Vance",
                "media_id": "series-70523",
                "rating": 9,
                "review_text": "Incredible time-loop storytelling. The casting across generational timelines is unmatched.",
                "is_spoiler": False,
                "spoiler_confidence": 0.10,
                "aspect_sentiments": {"story": 0.98, "acting": 0.88, "cinematography": 0.92, "pacing": 0.85},
                "created_at": "2024-02-10T14:30:00Z"
            }
        ]
        for r in sample_reviews:
            await insert_review(r)

        # Seed sample episode discussions
        sample_discussions = [
            {
                "id": str(uuid.uuid4()),
                "media_id": "series-115036",
                "user_id": DEMO_USER_ID,
                "user_name": "Alex 'Noir' Vance",
                "season_episode": "S01E04",
                "title": "Helly's rebellion in the break room",
                "content": "The psychological tension in this episode is palpable. The lighting and sterile office environment make it suffocating.",
                "is_spoiler": False,
                "sentiment_score": 0.82,
                "created_at": "2024-02-15T10:00:00Z"
            },
            {
                "id": str(uuid.uuid4()),
                "media_id": "series-115036",
                "user_id": "usr-external-002",
                "user_name": "Marcus Kane",
                "season_episode": "S01E09",
                "title": "Season Finale twist revealed!",
                "content": "Major spoiler alert: Helly turns out to be an Eagan herself! That ending cliffhanger was unreal.",
                "is_spoiler": True,
                "sentiment_score": 0.90,
                "created_at": "2024-02-20T16:00:00Z"
            },
            {
                "id": str(uuid.uuid4()),
                "media_id": "anime-1535",
                "user_id": DEMO_USER_ID,
                "user_name": "Alex 'Noir' Vance",
                "season_episode": "S01E02",
                "title": "L introduces himself to the world",
                "content": "The broadcast trap in Shinjuku is one of the smartest chess moves in anime history.",
                "is_spoiler": False,
                "sentiment_score": 0.94,
                "created_at": "2024-03-01T09:00:00Z"
            }
        ]
        for d in sample_discussions:
            await insert_discussion(d)


# --- USER REPOSITORY ---

async def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    db = get_db()
    if db is not None:
        try:
            doc = await db.users.find_one({"email": email})
            if doc:
                return clean_doc(doc)
        except Exception:
            pass
    return clean_doc(_mem_users.get(email))


async def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    db = get_db()
    if db is not None:
        try:
            doc = await db.users.find_one({"id": user_id})
            if doc:
                return clean_doc(doc)
        except Exception:
            pass
    for u in _mem_users.values():
        if u.get("id") == user_id:
            return clean_doc(u)
    return None


async def insert_user(user_doc: Dict[str, Any]) -> Dict[str, Any]:
    cleaned = clean_doc(user_doc) or dict(user_doc)
    doc_copy = dict(cleaned)
    db = get_db()
    if db is not None:
        try:
            await db.users.insert_one(doc_copy)
            cleaned["_id"] = str(doc_copy.get("_id", cleaned.get("id")))
        except Exception:
            pass
    _mem_users[cleaned["email"]] = cleaned
    return cleaned


async def update_user(user_id: str, updates: Dict[str, Any]) -> bool:
    db = get_db()
    if db is not None:
        try:
            res = await db.users.update_one({"id": user_id}, {"$set": updates})
            return res.modified_count > 0
        except Exception:
            pass
    for email, u in _mem_users.items():
        if u.get("id") == user_id:
            u.update(updates)
            return True
    return False


# --- WATCHLIST REPOSITORY ---

async def get_user_watchlist(user_id: str) -> List[Dict[str, Any]]:
    db = get_db()
    if db is not None:
        try:
            cursor = db.watchlists.find({"user_id": user_id})
            items = await cursor.to_list(length=100)
            return clean_docs(items)
        except Exception:
            pass
    return clean_docs([w for w in _mem_watchlists.values() if w.get("user_id") == user_id])


async def upsert_watchlist_item(
    user_id: str,
    media_id: str,
    status: str,
    progress_season: int = 1,
    progress_episode: int = 1
) -> Dict[str, Any]:
    doc = {
        "id": f"{user_id}_{media_id}",
        "user_id": user_id,
        "media_id": media_id,
        "status": status,
        "progress_season": progress_season,
        "progress_episode": progress_episode,
        "updated_at": datetime.utcnow().isoformat()
    }
    db = get_db()
    if db is not None:
        try:
            await db.watchlists.update_one(
                {"user_id": user_id, "media_id": media_id},
                {"$set": doc},
                upsert=True
            )
            return clean_doc(doc)
        except Exception:
            pass
    _mem_watchlists[doc["id"]] = clean_doc(doc)
    return clean_doc(doc)


async def delete_watchlist_item(user_id: str, media_id: str) -> bool:
    key = f"{user_id}_{media_id}"
    db = get_db()
    if db is not None:
        try:
            res = await db.watchlists.delete_one({"user_id": user_id, "media_id": media_id})
            return res.deleted_count > 0
        except Exception:
            pass
    if key in _mem_watchlists:
        del _mem_watchlists[key]
        return True
    return False


# --- REVIEWS REPOSITORY ---

async def get_media_reviews(media_id: str) -> List[Dict[str, Any]]:
    db = get_db()
    if db is not None:
        try:
            cursor = db.reviews.find({"media_id": media_id}).sort("created_at", -1)
            items = await cursor.to_list(length=100)
            return clean_docs(items)
        except Exception:
            pass
    return clean_docs([r for r in _mem_reviews if r.get("media_id") == media_id])


async def get_user_reviews(user_id: str) -> List[Dict[str, Any]]:
    db = get_db()
    if db is not None:
        try:
            cursor = db.reviews.find({"user_id": user_id}).sort("created_at", -1)
            items = await cursor.to_list(length=100)
            return clean_docs(items)
        except Exception:
            pass
    return clean_docs([r for r in _mem_reviews if r.get("user_id") == user_id])


async def insert_review(review_doc: Dict[str, Any]) -> Dict[str, Any]:
    cleaned = clean_doc(review_doc) or dict(review_doc)
    doc_copy = dict(cleaned)
    db = get_db()
    if db is not None:
        try:
            await db.reviews.insert_one(doc_copy)
            cleaned["_id"] = str(doc_copy.get("_id", cleaned.get("id")))
        except Exception:
            pass
    _mem_reviews.append(cleaned)
    return cleaned


# --- DISCUSSIONS REPOSITORY ---

async def get_media_discussions(media_id: str) -> List[Dict[str, Any]]:
    db = get_db()
    if db is not None:
        try:
            cursor = db.discussions.find({"media_id": media_id}).sort("created_at", -1)
            items = await cursor.to_list(length=100)
            return clean_docs(items)
        except Exception:
            pass
    return clean_docs([d for d in _mem_discussions if d.get("media_id") == media_id])


async def insert_discussion(discussion_doc: Dict[str, Any]) -> Dict[str, Any]:
    cleaned = clean_doc(discussion_doc) or dict(discussion_doc)
    doc_copy = dict(cleaned)
    db = get_db()
    if db is not None:
        try:
            await db.discussions.insert_one(doc_copy)
            cleaned["_id"] = str(doc_copy.get("_id", cleaned.get("id")))
        except Exception:
            pass
    _mem_discussions.append(cleaned)
    return cleaned
