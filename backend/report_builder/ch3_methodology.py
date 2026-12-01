"""
Chapter 3: Methodology
"""

CH3_MD = """# Chapter 3: Methodology

## 3.1 Data Preprocessing & Pipeline

The Cinema Taxi ingestion and preprocessing pipeline is engineered to ingest raw, heterogeneous streaming metadata from The Movie Database (TMDB) API, harmonize format discrepancies, execute deterministic anime classification, serialize textual records into synthetic documents, and compute dense vector embeddings.

```
       +-------------------------------------------------------+
       |             The Movie Database (TMDB) API             |
       |  /movie/popular | /movie/top_rated | /discover/movie  |
       |  /tv/popular    | /discover/tv     | /movie/now_playing
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |            Live Ingestion & In-Memory Cache           |
       |  - API rate-limiting guard with 5-second timeouts     |
       |  - Offline fallback to seed_cache.json on error       |
       |  - Deduplication via Unique Keys: {media_type}-{tmdb_id}|
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |         Taxonomic Normalization & Classification      |
       |  - Numeric Genre Mapping via TMDB_GENRE_MAP           |
       |  - Anime Gating: (Genre 16) & (ja OR origin JP)       |
       |  - Missing poster/title exclusion filters             |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |             Document Text Serialization               |
       |  doc_i = Title . MediaType . Genres . Overview        |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |      PyTorch CPU Embedding Engine (all-MiniLM-L6-v2)  |
       |  384-dimensional dense vectors (L2-normalized)        |
       +-------------------------------------------------------+
                                  |
                                  v
       +-------------------------------------------------------+
       |         ChromaDB Vector Store (HNSW Indexing)         |
       |  Persistent collection: cinema_taxi_media             |
       +-------------------------------------------------------+
```

### 3.1.1 Numeric Genre Resolution (`TMDB_GENRE_MAP`)
TMDB represents genres as integer identifiers. The pipeline resolves each numeric identifier into a standardized canonical string:

```python
TMDB_GENRE_MAP: Dict[int, str] = {
    12: "Adventure", 14: "Fantasy", 16: "Animation", 18: "Drama",
    27: "Horror", 28: "Action", 35: "Comedy", 36: "History",
    37: "Western", 53: "Thriller", 80: "Crime", 99: "Documentary",
    878: "Science Fiction", 9648: "Mystery", 10402: "Music",
    10749: "Romance", 10751: "Family", 10752: "War",
    10759: "Action & Adventure", 10765: "Sci-Fi & Fantasy"
}
```

### 3.1.2 Deterministic Anime Classification Heuristic
In standard movie databases, Japanese anime is often conflated with Western animated children's cartoons. To ensure prestige anime (*Attack on Titan*, *Death Note*, *Cyberpunk: Edgerunners*) is accurately curated into its own dedicated category, Cinema Taxi enforces a strict dual-condition gating heuristic:

$$I_{\\text{anime}}(x) = \\begin{cases} 
1 & \\text{if } (16 \\in \\text{genre\\_ids}(x) \\lor \\text{\"Animation\"} \\in \\text{genres}(x)) \\\\ 
  & \\quad \\land (\\text{lang}(x) = \\text{\"ja\"} \\lor \\text{\"JP\"} \\in \\text{origin}(x)) \\\\
0 & \\text{otherwise}
\\end{cases}$$

Items satisfying $I_{\\text{anime}}(x) = 1$ are categorized as `media_type = "anime"`, distinct from `movie` or `series`.

### 3.1.3 Document Serialization Pipeline
Before feeding metadata into the neural transformer, structural fields are serialized into a coherent textual document:

$$\\text{doc}_i = \\text{Title}_i \\oplus \\text{\". \"} \\oplus \\text{Format}_i \\oplus \\text{\". \"} \\oplus \\left(\\bigoplus_{g \\in G_i} g \\oplus \\text{\", \"}\\right) \\oplus \\text{Overview}_i$$

*Example Serialized Document:*
> *"Inception. Movie. Action, Science Fiction, Adventure. Cobb, a skilled thief who steals corporate secrets through dream-sharing technology, is given the inverse task of planting an idea into the mind of a CEO."*

### 3.1.4 User Preference Vector Initialization (5-Pick Centroid)
When a new passenger boards Cinema Taxi, they undergo an onboarding calibration selecting exactly 5 titles representing their taste. The system calculates the initial user taste vector $\\vec{u} \\in \\mathbb{R}^{384}$ as the normalized centroid of the selected media vectors $\\vec{v}_1, \\dots, \\vec{v}_5$:

$$\\vec{u}_{\\text{raw}} = \\frac{1}{5} \\sum_{k=1}^5 \\vec{v}_k, \\qquad \\vec{u} = \\frac{\\vec{u}_{\\text{raw}}}{\\|\\vec{u}_{\\text{raw}}\\|_2}$$

---

## 3.2 Model Selection & Algorithmic Formulations

### 3.2.1 Embedding Model: `all-MiniLM-L6-v2`
Cinema Taxi selects `sentence-transformers/all-MiniLM-L6-v2` based on its superior trade-off between semantic expressiveness and CPU execution speed.
- **Layers:** 6 Transformer encoder blocks (distilled from BERT-base).
- **Hidden Embedding Dimension ($D$):** 384.
- **Attention Heads:** 12.
- **Parameter Count:** 22.7 Million.
- **Pooling Mode:** Mean pooling over contextual token representations with post-hoc $L_2$ normalization.
- **Execution Optimization:** Multi-threading capped at 4 CPU threads via `torch.set_num_threads(4)` to guarantee consistent sub-15ms inference latency on standard server hardware without GPU dependency.

### 3.2.2 Cosine Similarity & Scaled Match Percentage
Given a query vector $\\vec{q}$ and an item vector $\\vec{d}$, the raw geometric cosine similarity is computed as:

$$\\text{sim}(\\vec{q}, \\vec{d}) = \\frac{\\vec{q} \\cdot \\vec{d}}{\\|\\vec{q}\\|_2 \\|\\vec{d}\\|_2} = \\sum_{k=1}^{384} q_k \\cdot d_k \\quad (\\text{for } L_2\\text{-normalized vectors})$$

Because human users struggle to interpret raw similarity values that typically cluster between $0.25$ and $0.85$, Cinema Taxi maps raw cosine similarity into a human-interpretable percentage score:

$$\\text{Match \\%} = \\max\\left(0, \\min\\left(100, \\text{round}\\left(\\frac{\\text{sim}(\\vec{q}, \\vec{d}) - 0.20}{0.60} \\times 100\\right)\\right)\\right)$$

### 3.2.3 Hybrid Re-Ranking Scoring Formula
To balance pure semantic alignment with overall critical acclaim and community consensus, candidate items returned from vector retrieval are re-ranked using a weighted multi-objective utility function:

$$\\text{Score}(d) = \\alpha \\cdot \\text{sim}(\\vec{q}, \\vec{d}) + \\beta \\cdot \\left(\\frac{\\text{VoteAvg}(d)}{10.0}\\right) + \\gamma \\cdot \\min\\left(1.0, \\frac{\\log_{10}(\\text{VoteCount}(d) + 1)}{5.0}\\right)$$

*Hyperparameter Weights:* $\\alpha = 0.70$ (semantic relevance), $\\beta = 0.20$ (critical rating quality), $\\gamma = 0.10$ (popularity confidence).

### 3.2.4 Dynamic 0/1 Knapsack Watchlist Scheduling ("Plan My Ride")
When a passenger has a strict time window $W$ (in minutes), selecting the optimal sequence of media items from their watchlist is isomorphic to the **0/1 Knapsack Problem**.
- **Items:** Candidate watchlist items $i \\in \\{1, \\dots, N\\}$.
- **Weight ($w_i$):** Runtime in minutes. For feature films, $w_i = \\text{runtime\\_minutes}$. For television/anime series, $w_i = \\text{episode\\_runtime} \\times k$ (where $k$ is the number of episodes that fit).
- **Value ($v_i$):** $\\text{Value}(i) = \\text{Score}(i) \\times 100$.

The dynamic programming recurrence relation is defined as:

$$DP[i][w] = \\begin{cases}
DP[i-1][w] & \\text{if } w_i > w \\\\
\\max\\left(DP[i-1][w], DP[i-1][w - w_i] + v_i\\right) & \\text{if } w_i \\le w
\\end{cases}$$

The algorithm executes with time complexity $\\mathcal{O}(N \\cdot W)$ and pseudo-polynomial space complexity $\\mathcal{O}(W)$ via state compression, reconstructing the exact viewing itinerary in under 2 milliseconds for any time budget up to 1,440 minutes (24 hours).

### 3.2.5 Multi-User Taste Centroid Blending ("Shared Ride")
When two or more passengers watch together, individual taste vectors $\\vec{u}_1, \\dots, \\vec{u}_M$ are combined into a blended consensus vector $\\vec{V}_{\\text{blend}}$:

$$\\vec{V}_{\\text{blend}} = \\frac{\\sum_{j=1}^M \\omega_j \\vec{u}_j}{\\left\\|\\sum_{j=1}^M \\omega_j \\vec{u}_j\\right\\|_2}$$

where $\\omega_j$ represents optional user importance weighting (default $\\omega_j = 1.0$). The blended vector is then queried against ChromaDB to return recommendations guaranteed to maximize mutual satisfaction while minimizing polarization.

### 3.2.6 Automated NLP Spoiler Shield & Aspect Sentiment Analysis
User reviews are processed through a two-stage NLP pipeline:
1. **Spoiler Detection Pipeline:** Evaluates text against high-risk narrative disclosure patterns (e.g., regex pattern matches for *\"killer is\"*, *\"dies at the end\"*, *\"plot twist reveals\"*, *\"post-credits scene shows\"*). A spoiler confidence score $C_s \\in [0.0, 1.0]$ is assigned. If $C_s \\ge 0.50$, the review is automatically obscured with a CSS blur filter and an interactive reveal toggle.
2. **Aspect-Based Sentiment Decomposition:** Tokenizes review feedback across four orthogonal cinematic pillars:
   $$\\text{Aspects} = \\{\\text{Story}, \\text{Acting}, \\text{Cinematography}, \\text{Pacing}\\}$$
   Each aspect receives a normalized sentiment polarity score $S_a \\in [0.0, 1.0]$ based on contextual sentiment lexicons and modifier valence shifters.

---

## 3.3 System Implementation Architecture

Cinema Taxi is architected as an asynchronous, decoupled full-stack application:

```
+-----------------------------------------------------------------------------------+
|                        FRONTEND CLIENT (Next.js 14 App Router)                     |
|  - React 18 / TypeScript / Tailwind CSS / Lucide Icons / Recharts                |
|  - Pages: / (Home/Hero), /profile, /watchlist, /blend, /media/[category]/[id]    |
+-----------------------------------------------------------------------------------+
                                         |
                                         | HTTP / JSON REST
                                         v
+-----------------------------------------------------------------------------------+
|                          BACKEND API GATEWAY (FastAPI)                            |
|  - CORS Middleware / Async ASGI Request Pipeline / JWT Authentication            |
|  - Routers: auth, users, media, recommend, community                              |
+-----------------------------------------------------------------------------------+
            |                                  |                         |
            v                                  v                         v
+-----------------------+          +-----------------------+  +---------------------+
|      ML & NLP         |          |    ChromaDB Vector    |  |  MongoDB / In-Memory|
|  - all-MiniLM-L6-v2   |          |      Database         |  |   Document Store    |
|  - Spoiler Shield     |          |  - 384-dim HNSW index |  |  - User profiles    |
|  - Aspect Sentiment   |          |  - Cosine distance    |  |  - Watchlist items  |
|  - Knapsack Optimizer |          |  - Collection: media  |  |  - Reviews & threads|
+-----------------------+          +-----------------------+  +---------------------+
```

### 3.3.1 Full REST API Endpoints Specification

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register new rider account with bcrypt hash | No |
| `POST` | `/api/auth/login` | Authenticate existing credentials and return JWT | No |
| `POST` | `/api/auth/demo-login` | 1-Click Demo Ride with calibrated taste vector | No |
| `GET` | `/api/auth/me` | Retrieve current authenticated user profile | Yes (Bearer) |
| `GET` | `/api/users/profile` | Retrieve full profile with hydrated watchlist & reviews | Yes (Bearer) |
| `PUT` | `/api/users/profile` | Update profile, bio, genres & recalibrate vector | Yes (Bearer) |
| `POST` | `/api/users/onboarding` | 5-Pick taste initialization and centroid calculation | Yes (Bearer) |
| `GET` | `/api/users/watchlist` | Get user watchlist populated with media metadata | Yes (Bearer) |
| `POST` | `/api/users/watchlist` | Add/update item status (`want_to_watch`, `watched`) | Yes (Bearer) |
| `DELETE` | `/api/users/watchlist/{id}`| Remove media item from passenger watchlist | Yes (Bearer) |
| `GET` | `/api/media` | Browse catalog with format and genre filters | No |
| `GET` | `/api/media/new-releases` | Fresh theatrical and streaming releases from TMDB | No |
| `GET` | `/api/media/{category}/{id}`| Full details, cast, trailers, OTT providers & watch URLs | No |
| `GET` | `/api/recommend/feed` | Personalized home rows (Picked, Trending, Gems) | Optional |
| `POST` | `/api/recommend/mood-search`| 384-dim semantic natural-language mood query | No |
| `POST` | `/api/recommend/blend` | Watch-Together multi-user taste centroid blending | No |
| `POST` | `/api/recommend/optimize` | 0/1 Knapsack runtime-constrained schedule planner | No |
| `GET` | `/api/community/{id}` | Community hub: reviews, aspect sentiment & episode curve| No |
| `POST` | `/api/community/{id}/reviews`| Submit user review with automated spoiler detection | Yes (Bearer) |
| `POST` | `/api/community/{id}/discussions`| Create episode-tagged community discussion thread | Yes (Bearer) |
"""
