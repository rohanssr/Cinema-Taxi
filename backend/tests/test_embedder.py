import pytest
import math
import numpy as np

from app.ml.embedder import (
    encode_text,
    encode_media,
    compute_taste_vector,
    update_taste_vector,
    blend_taste_vectors,
    cosine_similarity,
    similarity_percentage,
    explain_overlap,
    EMBEDDING_DIM
)


def test_encode_text_dimensions():
    vec = encode_text("A dark neo-noir detective thriller set in Tokyo.")
    assert isinstance(vec, list)
    assert len(vec) == EMBEDDING_DIM
    norm = math.sqrt(sum(x * x for x in vec))
    assert pytest.approx(norm, rel=1e-2) == 1.0


def test_encode_media_integration():
    vec = encode_media(
        title="Cyberpunk: Edgerunners",
        overview="A street kid becomes an outlaw mercenary in a futuristic neon city.",
        genres=["Animation", "Action", "Science Fiction"],
        media_type="anime"
    )
    assert isinstance(vec, list)
    assert len(vec) == EMBEDDING_DIM
    assert any(abs(x) > 1e-4 for x in vec)


def test_compute_taste_vector():
    v1 = encode_text("cyberpunk anime neon dystopia")
    v2 = encode_text("sci-fi futuristic artificial intelligence")
    v3 = encode_text("dark psychological crime thriller")

    taste = compute_taste_vector([v1, v2, v3])
    assert len(taste) == EMBEDDING_DIM
    norm = math.sqrt(sum(x * x for x in taste))
    assert pytest.approx(norm, rel=1e-2) == 1.0

    # Test empty input returns zero vector
    empty_taste = compute_taste_vector([])
    assert len(empty_taste) == EMBEDDING_DIM
    assert all(x == 0.0 for x in empty_taste)


def test_update_taste_vector():
    current_taste = encode_text("anime psychological thriller")
    new_item = encode_text("cozy cooking drama")

    updated = update_taste_vector(current_taste, new_item, learning_rate=0.2)
    assert len(updated) == EMBEDDING_DIM

    # Similarity to new item should increase compared to current taste alone
    sim_before = cosine_similarity(current_taste, new_item)
    sim_after = cosine_similarity(updated, new_item)
    assert sim_after > sim_before


def test_blend_taste_vectors():
    t1 = encode_text("space sci-fi adventure")
    t2 = encode_text("period romance drama")
    blended = blend_taste_vectors(t1, t2, 0.5, 0.5)

    assert len(blended) == EMBEDDING_DIM
    # Blended should have positive similarity to both
    assert cosine_similarity(blended, t1) > 0.0
    assert cosine_similarity(blended, t2) > 0.0


def test_cosine_similarity_and_percentage():
    v1 = encode_text("dark crime mystery")
    # Same vector should have similarity 1.0 and 100%
    sim = cosine_similarity(v1, v1)
    pct = similarity_percentage(v1, v1)
    assert pytest.approx(sim, abs=1e-3) == 1.0
    assert pct == 100


def test_explain_overlap():
    query = "dark psychological thriller with unreliable narrator"
    overview = "A psychological study of an unreliable detective solving a dark crime."
    genres = ["Mystery", "Thriller"]

    pills = explain_overlap(query, overview, genres)
    assert isinstance(pills, list)
    assert len(pills) > 0
    # Should catch either Thriller, Psychological, Dark, or Mystery
    assert any(p in ["Thriller", "Psychological", "Dark", "Mystery"] for p in pills)
