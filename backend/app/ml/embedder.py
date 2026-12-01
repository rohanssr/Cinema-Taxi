import os
import re
import math
import logging
from typing import List, Optional, Union
import numpy as np

# Ensure CPU multi-threading safety
try:
    import torch
    torch.set_num_threads(4)
except ImportError:
    pass

logger = logging.getLogger("cinema_taxi.embedder")

_model = None
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

# Curated mood and thematic keywords for rich explanation pills
COMMON_MOOD_KEYWORDS = [
    "dark", "psychological", "noir", "thriller", "mystery", "cyberpunk",
    "dystopian", "scifi", "sci-fi", "time loop", "unreliable narrator",
    "melancholic", "existential", "cozy", "wholesome", "feel-good",
    "heartwarming", "coming of age", "revenge", "gritty", "action",
    "adventure", "heist", "supernatural", "horror", "mind-bending",
    "space", "philosophical", "epic", "crime", "romance", "comedy",
    "friendship", "samurai", "fantasy", "steampunk", "suspense",
    "plot twist", "fast-paced", "slow burn", "cerebral", "atmospheric"
]


def get_embedder_model():
    """Lazy load singleton SentenceTransformer model on CPU."""
    global _model
    if _model is None:
        logger.info("Loading embedding model %s on CPU...", MODEL_NAME)
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer(MODEL_NAME, device="cpu")
            logger.info("Embedding model loaded successfully.")
        except Exception as exc:
            logger.warning("Failed to load SentenceTransformer: %s. Using fallback vectorizer.", exc)
            _model = "FALLBACK"
    return _model


def _fallback_hash_vector(text: str, dim: int = EMBEDDING_DIM) -> List[float]:
    """Deterministic fallback vector representation when transformers are downloading or offline."""
    vec = np.zeros(dim, dtype=np.float32)
    words = re.findall(r"\w+", text.lower())
    if not words:
        vec[0] = 1.0
        return vec.tolist()
    for i, word in enumerate(words):
        h = hash(word)
        idx = abs(h) % dim
        sign = 1.0 if (h >> 1) % 2 == 0 else -1.0
        vec[idx] += sign / (math.sqrt(i + 1))
    norm = np.linalg.norm(vec)
    if norm > 1e-6:
        vec = vec / norm
    return vec.tolist()


def encode_text(text: str) -> List[float]:
    """Encode an arbitrary text string into a 384-dimensional normalized vector."""
    if not text or not text.strip():
        text = "cinema entertainment"

    model = get_embedder_model()
    if model != "FALLBACK" and model is not None:
        try:
            vec = model.encode(text, convert_to_numpy=True, normalize_embeddings=True)
            return vec.tolist()
        except Exception as exc:
            logger.warning("Error during model.encode: %s. Using fallback.", exc)

    return _fallback_hash_vector(text)


def encode_media(
    title: str,
    overview: str,
    genres: List[str],
    media_type: str = "movie"
) -> List[float]:
    """
    Encode a media entity into a contextual vector blending its title,
    format (movie, series, anime), genre tags, and thematic synopsis.
    """
    genre_str = ", ".join(genres) if genres else "Unknown"
    format_label = "Anime" if media_type == "anime" else ("TV Series" if media_type == "series" else "Movie")
    
    prompt = (
        f"Title: {title}. Format: {format_label}. Genres: {genre_str}. "
        f"Synopsis: {overview}"
    )
    return encode_text(prompt)


def compute_taste_vector(
    media_vectors: List[List[float]],
    weights: Optional[List[float]] = None
) -> List[float]:
    """
    Compute a normalized centroid taste vector representing the user's
    aggregate preference profile across selected or watched media.
    """
    if not media_vectors:
        return np.zeros(EMBEDDING_DIM, dtype=np.float32).tolist()

    arr = np.array(media_vectors, dtype=np.float32)
    
    if weights is not None and len(weights) == len(media_vectors):
        w = np.array(weights, dtype=np.float32).reshape(-1, 1)
        w_sum = np.sum(w)
        if w_sum > 1e-6:
            centroid = np.sum(arr * w, axis=0) / w_sum
        else:
            centroid = np.mean(arr, axis=0)
    else:
        centroid = np.mean(arr, axis=0)

    norm = np.linalg.norm(centroid)
    if norm > 1e-6:
        centroid = centroid / norm
    return centroid.tolist()


def update_taste_vector(
    current_taste: List[float],
    new_item_vector: List[float],
    learning_rate: float = 0.15
) -> List[float]:
    """
    Dynamically shift user taste vector toward a newly rated item
    (e.g., when rated 4+ stars) using exponential moving average.
    """
    curr = np.array(current_taste, dtype=np.float32)
    item = np.array(new_item_vector, dtype=np.float32)

    # If current taste is empty or uninitialized
    if np.linalg.norm(curr) < 1e-6:
        item_norm = np.linalg.norm(item)
        return (item / item_norm).tolist() if item_norm > 1e-6 else item.tolist()

    updated = (1.0 - learning_rate) * curr + learning_rate * item
    norm = np.linalg.norm(updated)
    if norm > 1e-6:
        updated = updated / norm
    return updated.tolist()


def blend_taste_vectors(
    taste_a: List[float],
    taste_b: List[float],
    weight_a: float = 0.5,
    weight_b: float = 0.5
) -> List[float]:
    """Blend two riders' taste vectors for Shared Ride / Watch-Together mode."""
    a = np.array(taste_a, dtype=np.float32)
    b = np.array(taste_b, dtype=np.float32)
    blended = weight_a * a + weight_b * b
    norm = np.linalg.norm(blended)
    if norm > 1e-6:
        blended = blended / norm
    return blended.tolist()


def cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """Compute cosine similarity between two vectors (-1.0 to 1.0)."""
    v1 = np.array(vec1, dtype=np.float32)
    v2 = np.array(vec2, dtype=np.float32)
    
    n1 = np.linalg.norm(v1)
    n2 = np.linalg.norm(v2)
    if n1 < 1e-6 or n2 < 1e-6:
        return 0.0
    
    sim = float(np.dot(v1, v2) / (n1 * n2))
    return max(-1.0, min(1.0, sim))


def similarity_percentage(vec1: List[float], vec2: List[float]) -> int:
    """Map cosine similarity to a natural 0 - 100% match indicator."""
    sim = cosine_similarity(vec1, vec2)
    # Cosine ranges from -1 to 1; for media embeddings typically 0.2 to 0.85
    # Normalize to a user-friendly score:
    # 0.7+ is 90%+, 0.4 is ~70%, <= 0 is 0%
    score = (sim + 1.0) / 2.0 * 100.0
    return int(round(max(0.0, min(100.0, score))))


def explain_overlap(
    query: str,
    target_overview: str,
    target_genres: List[str]
) -> List[str]:
    """
    Extract overlapping thematic, mood, and genre pills between a
    natural-language search query and a media item.
    """
    query_lower = query.lower()
    combined_target = (target_overview + " " + " ".join(target_genres)).lower()
    matched_pills = []

    # 1. Check genre overlaps
    for g in target_genres:
        if g.lower() in query_lower and g not in matched_pills:
            matched_pills.append(g)

    # 2. Check mood & theme keywords
    for kw in COMMON_MOOD_KEYWORDS:
        # Check if keyword or related phrasing appears in both query and target
        if kw in query_lower and (kw in combined_target or any(kw in g.lower() for g in target_genres)):
            title_kw = kw.title()
            if title_kw not in matched_pills:
                matched_pills.append(title_kw)

    # 3. If no direct keyword overlap found, extract top relevant genre/mood tags
    if not matched_pills:
        for g in target_genres[:2]:
            matched_pills.append(g)
        # Check if query had a mood keyword we can highlight
        for kw in COMMON_MOOD_KEYWORDS:
            if kw in query_lower:
                matched_pills.append(kw.title())
                break

    return matched_pills[:4]
