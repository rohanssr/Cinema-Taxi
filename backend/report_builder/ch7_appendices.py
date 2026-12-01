"""
Chapter 7: Appendices
"""

CH7_MD = """# Chapter 7: Appendices

## 7.1 Key Source Code Excerpts

### Listing 7.1: Vector Encoding & Taste Centroid Math (`backend/app/ml/embedder.py`)
```python
def encode_text(text: str) -> List[float]:
    \"\"\"Encode an arbitrary text string into a 384-dimensional normalized vector.\"\"\"
    if not text or not text.strip():
        text = "cinema entertainment"
    model = get_embedder_model()
    if model != "FALLBACK" and hasattr(model, "encode"):
        try:
            vec = model.encode(text.strip(), convert_to_numpy=True, normalize_embeddings=True)
            return vec.tolist()
        except Exception:
            return _fallback_hash_vector(text)
    return _fallback_hash_vector(text)

def compute_taste_vector(vectors: List[List[float]]) -> List[float]:
    \"\"\"Calculate the normalized centroid of multiple media preference vectors.\"\"\"
    if not vectors:
        return [0.0] * EMBEDDING_DIM
    arr = np.array(vectors, dtype=np.float32)
    mean_vec = np.mean(arr, axis=0)
    norm = np.linalg.norm(mean_vec)
    if norm > 1e-6:
        mean_vec = mean_vec / norm
    return mean_vec.tolist()

def blend_taste_vectors(vec1: List[float], vec2: List[float], weight1: float = 0.5) -> List[float]:
    \"\"\"Blend two taste vectors using weighted geometric interpolation.\"\"\"
    a1 = np.array(vec1, dtype=np.float32)
    a2 = np.array(vec2, dtype=np.float32)
    blended = weight1 * a1 + (1.0 - weight1) * a2
    norm = np.linalg.norm(blended)
    if norm > 1e-6:
        blended = blended / norm
    return blended.tolist()
```

### Listing 7.2: TMDB Fetching, Deduplication & Anime Gating (`backend/app/ml/seed_vectors.py`)
```python
def is_anime(item: Dict[str, Any]) -> bool:
    \"\"\"Check if item matches Animation genre (16) and Japanese origin.\"\"\"
    genre_ids = item.get("genre_ids", [])
    genres = item.get("genres", [])
    has_anim_id = 16 in genre_ids
    has_anim_name = any(
        (isinstance(g, dict) and g.get("id") == 16) or
        (isinstance(g, dict) and g.get("name", "").lower() == "animation") or
        (isinstance(g, str) and g.lower() == "animation")
        for g in genres
    )
    is_animation = has_anim_id or has_anim_name

    orig_lang = item.get("original_language", "")
    origin_country = item.get("origin_country", [])
    if isinstance(origin_country, str):
        origin_country = [origin_country]
    elif not isinstance(origin_country, list):
        origin_country = []

    is_japanese = (orig_lang == "ja") or ("JP" in origin_country)
    return is_animation and is_japanese

def merge_catalogs(base_items: List[Dict[str, Any]], new_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    \"\"\"Merge live fetched items with base items, deduplicating on tmdb_id and media_type.\"\"\"
    merged_map = {}
    for item in base_items:
        key = (item.get("tmdb_id"), item.get("media_type"))
        merged_map[key] = item
    for item in new_items:
        key = (item.get("tmdb_id"), item.get("media_type"))
        merged_map[key] = item
    return list(merged_map.values())
```

### Listing 7.3: Direct OTT Deep-Link Engine (`backend/app/services/tmdb_service.py`)
```python
def build_provider_watch_url(provider_name: str, title: str, fallback_link: Optional[str] = None) -> str:
    \"\"\"
    Generate direct deep-link search/watch URL for major OTT platforms using URL-encoded title.
    Falls back to fallback_link or JustWatch if the platform is unrecognized.
    \"\"\"
    encoded_title = urllib.parse.quote_plus(title.strip()) if title else ""
    p_lower = (provider_name or "").lower().strip()

    if "netflix" in p_lower:
        return f"https://www.netflix.com/search?q={encoded_title}"
    elif "prime" in p_lower or "amazon" in p_lower:
        return f"https://www.primevideo.com/search/ref=atv_nb_sr?phrase={encoded_title}"
    elif "hotstar" in p_lower or "disney" in p_lower:
        return f"https://www.hotstar.com/in/explore?search_query={encoded_title}"
    elif "jiocinema" in p_lower or "jio cinema" in p_lower:
        return f"https://www.jiocinema.com/search/{encoded_title}"
    elif "crunchyroll" in p_lower:
        return f"https://www.crunchyroll.com/search?q={encoded_title}"
    elif "apple" in p_lower:
        return f"https://tv.apple.com/in/search?term={encoded_title}"
    elif "sonyliv" in p_lower or "sony liv" in p_lower or "sony" in p_lower:
        return f"https://www.sonyliv.com/search/{encoded_title}"
    elif "zee5" in p_lower or "zee" in p_lower:
        return f"https://www.zee5.com/search?q={encoded_title}"
    elif "youtube" in p_lower:
        return f"https://www.youtube.com/results?search_query={encoded_title}"
    elif fallback_link and fallback_link.startswith("http"):
        return fallback_link
    else:
        return f"https://www.justwatch.com/in/search?q={encoded_title}"
```

---

## 7.2 Comprehensive Test Suite Verification Table

| Test Identifier | Test File | Component / Subsystem | Tested Functionality | Status |
| :--- | :--- | :--- | :--- | :--- |
| `test_health_check` | `test_api_routes.py` | API Gateway | `/health` status and operational mode check | **PASSED** |
| `test_demo_login` | `test_api_routes.py` | Authentication | 1-Click Demo Ride token creation & user seed | **PASSED** |
| `test_register_login_and_me` | `test_api_routes.py` | Authentication | Signup, bcrypt validation, JWT session validation | **PASSED** |
| `test_onboarding` | `test_api_routes.py` | Recommendation | 5-Pick vector calibration endpoint | **PASSED** |
| `test_watchlist_crud_and_optimize` | `test_api_routes.py` | Watchlist Engine | CRUD operations and 0/1 Knapsack optimizer | **PASSED** |
| `test_feed_and_category_filtering`| `test_api_routes.py` | Recommendation | Category slicing for movies, series, and anime | **PASSED** |
| `test_mood_search_and_keyword_overlap` | `test_api_routes.py` | Vector Search | 384-dim semantic search and overlap tags | **PASSED** |
| `test_watch_together_blend` | `test_api_routes.py` | Centroid Blending | Multi-user taste vector consensus generation | **PASSED** |
| `test_media_details` | `test_api_routes.py` | Media Catalog | Detail retrieval, cast, trailers, OTT watch URLs | **PASSED** |
| `test_community_reviews_discussions_and_curves` | `test_api_routes.py` | Community Engine | Reviews, aspect sentiment, and episode rating curves | **PASSED** |
| `test_encode_text_dimensions` | `test_embedder.py` | Machine Learning | Sentence-Transformers output matches 384-dim vector | **PASSED** |
| `test_encode_media_integration` | `test_embedder.py` | Machine Learning | Title, overview, genres serialization and vectorization | **PASSED** |
| `test_compute_taste_vector` | `test_embedder.py` | Vector Math | Mathematical centroid of 5 preference vectors | **PASSED** |
| `test_update_taste_vector` | `test_embedder.py` | Vector Math | Incremental exponential moving average taste shift | **PASSED** |
| `test_blend_taste_vectors` | `test_embedder.py` | Vector Math | Weighted geometric blend of 2 user vectors | **PASSED** |
| `test_cosine_similarity_and_percentage` | `test_embedder.py` | Vector Math | Dot product calculation and percentage scaling | **PASSED** |
| `test_explain_overlap` | `test_embedder.py` | NLP Explainer | Keyword overlap extraction between query and item | **PASSED** |
| `test_detect_spoiler_positive` | `test_nlp_analyzer.py` | NLP Safety | High-confidence spoiler flag on plot disclosure text | **PASSED** |
| `test_detect_spoiler_negative` | `test_nlp_analyzer.py` | NLP Safety | Clean benign review text passes without spoiler flag | **PASSED** |
| `test_detect_spoiler_empty` | `test_nlp_analyzer.py` | NLP Safety | Empty text boundary condition handling | **PASSED** |
| `test_analyze_aspects_structure` | `test_nlp_analyzer.py` | Aspect NLP | Four pillars (Story, Acting, Visuals, Pacing) score validation | **PASSED** |
| `test_analyze_aspects_empty` | `test_nlp_analyzer.py` | Aspect NLP | Empty input fallback handling | **PASSED** |
"""
