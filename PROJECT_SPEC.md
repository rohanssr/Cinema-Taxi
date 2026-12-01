# Cinema Taxi — Product & Engineering Specification

## 1. Executive Summary & Vision
**Cinema Taxi** ("Hail your next watch") is a full-stack, AI-native media discovery and discussion web application designed to navigate users through films, television series, and anime. Built with a taxi/late-night urban aesthetic, Cinema Taxi combines vector semantic search, dynamic taste learning, aspect-based sentiment analysis, spoiler protection, and playlist optimization into a coherent experience.

The application operates entirely on **CPU-friendly, local open-source machine learning models** (`sentence-transformers` and lightweight Hugging Face sequence classification pipelines), requiring no proprietary AI API keys or expensive GPU/CUDA instances, while delivering sub-100ms vector search and real-time inference.

---

## 2. Technical Stack Matrix

| Layer | Technology | Details / Purpose |
| :--- | :--- | :--- |
| **Frontend Framework** | Next.js (App Router, React 19/18) | Server/Client components, SSR, static asset optimization |
| **Styling & Icons** | Tailwind CSS + Lucide React | Noir/Matinee palette, responsive layouts, micro-interactions |
| **Theme Engine** | `next-themes` | Class-based dark mode (`Late-Night Noir` default & `Daylight Matinee`) |
| **Charts & Visuals** | Recharts / Chart.js | Episode rating & sentiment curve charts |
| **Backend Framework**| FastAPI (Python 3.11+) | Async ASGI framework, high-throughput endpoints, Pydantic v2 validation |
| **Primary Database** | MongoDB (Motor async driver) | Document storage for users, metadata, reviews, watchlists, discussions |
| **Vector Database**  | ChromaDB (Embedded Persistent) | In-process DuckDB/Parquet vector index for 384-dim semantic embeddings |
| **Embedding Model**  | `sentence-transformers/all-MiniLM-L6-v2` | 384-dim semantic plot/mood vectors, fast CPU inference (~15ms/item) |
| **Classification ML**| Hugging Face `transformers` (distilbert/deberta/mnli) | Zero-shot / sequence classification for spoiler detection & aspect sentiment |
| **Metadata Ingestion**| TMDB API v3 (Bearer token) + `seed_cache.json` | High-res posters, trailers, episodes; 100% offline fallback cache |

---

## 3. Product Scope & Media Categorization

### 3.1 Categories
Cinema Taxi indexes three distinct entertainment formats:
1. **Movies (`movie`)**: Feature-length cinema.
2. **TV Series (`series`)**: Multi-season, episodic live-action or western television.
3. **Anime (`anime`)**: Animated episodic and feature-length productions originating from Japan.

### 3.2 Tagging & Classification Logic
When ingesting data from TMDB (or loading from `seed_cache.json`):
- Any item with TMDB Genre ID `16` (**Animation**) AND either `original_language == "ja"` or `"JP" in origin_country` is automatically tagged with `media_type: "anime"`.
- All other animated works (e.g., Pixar, DreamWorks, western adult animation) remain under `media_type: "movie"` or `media_type: "series"` with an `is_animation: true` flag.
- Category navigation pills allow instant filtering: `[ All ]`, `[ Movies ]`, `[ TV Series ]`, `[ Anime ]`.

---

## 4. UI/UX Design System: Noir & Matinee

### 4.1 Theme Configurations

#### Dark Mode: "Late-Night Noir" (Default)
- **Background Primary:** `#0B0D12` (Midnight Obsidian)
- **Background Secondary / Cards:** `#14171F` (Charcoal Slate)
- **Background Tertiary / Modals:** `#1E2330` (Steel Asphalt)
- **Border / Divider:** `#2A3245` (Subtle Grid)
- **Text Primary:** `#F8FAFC` (Ghost White)
- **Text Secondary / Muted:** `#94A3B8` (Streetlight Mist)
- **Primary Accent:** `#F59E0B` (Taxi Cab Amber)
- **Secondary Accent:** `#D97706` (Burnt Gold)
- **Accent Glow / Neon:** `rgba(245, 158, 11, 0.15)`

#### Light Mode: "Daylight Matinee"
- **Background Primary:** `#F8FAFC` (Clean Alabaster)
- **Background Secondary / Cards:** `#FFFFFF` (Pure Card White)
- **Background Tertiary / Modals:** `#F1F5F9` (Soft Fog)
- **Border / Divider:** `#E2E8F0` (Crisp Edge)
- **Text Primary:** `#0F172A` (Midnight Slate)
- **Text Secondary / Muted:** `#64748B` (Overcast Charcoal)
- **Primary Accent:** `#D97706` (Deep Taxi Amber)
- **Secondary Accent:** `#B45309` (Warm Ochre)

### 4.2 Hydration & Theme Safety
To prevent flash-of-unauthenticated-theme (FOUT) and React hydration mismatch warnings:
- `html` element rendered with `suppressHydrationWarning`.
- `ThemeProvider` configured with `attribute="class"`, `defaultTheme="dark"`, `enableSystem={false}`.

---

## 5. Core Features & System Architecture

```mermaid
flowchart TD
    User([User / Browser Client]) <--> NextJS[Next.js App Router Frontend]
    NextJS <-->|REST API + JWT| FastAPI[FastAPI Backend]
    
    subgraph Data & Search
        FastAPI <-->|Async Motor| Mongo[(MongoDB Document DB)]
        FastAPI <-->|Vector Cosine Query| Chroma[(ChromaDB Vector Store)]
        FastAPI <-->|HTTP Bearer| TMDB[TMDB API]
        FastAPI <-->|Local Fallback| SeedCache[seed_cache.json]
    end

    subgraph Local CPU AI Pipeline
        FastAPI --> MiniLM[sentence-transformers all-MiniLM-L6-v2]
        MiniLM -->|384-dim vector| Chroma
        FastAPI --> HFPipeline[Hugging Face Classifier Pipelines]
        HFPipeline -->|Binary classification| SpoilerShield[Spoiler Shield]
        HFPipeline -->|Aspect breakdown| AspectSentiment[Aspect Sentiment Analyzer]
    end
```

### 5.1 Auth, Cold-Start Onboarding & 1-Click Demo Ride
1. **User Authentication:**
   - Standard email/password signup and login with bcrypt hashing (salt rounds: 12) and JWT Bearer token generation (HS256).
2. **1-Click Demo Ride:**
   - Prominent button on login and landing page: **"Hail Demo Taxi"**.
   - Authenticates immediately as `demo@cinemataxi.local` (pre-seeded with 18 watch records, 6 ratings, and an existing calibrated taste vector favoring neo-noir, cyberpunk, and psychological anime).
3. **5-Pick Cold-Start Onboarding:**
   - New signups are routed to `/onboarding`.
   - Grid of 20 iconic titles across Movies, Series, and Anime.
   - The user picks exactly 5 titles.
   - Backend fetches the 384-dim embeddings of the 5 selections, computes their normalized centroid, and saves it as the user's initial `taste_vector`.

### 5.2 AI Recommendation Engine & Mood Search
1. **Natural-Language Mood Search:**
   - Query examples: *"rainy night in Tokyo with melancholic jazz vibes"*, *"smart whodunit mystery where everyone has secrets"*, *"cozy anime about cooking and friendship"*.
   - Backend embeds query into a 384-dim vector using `all-MiniLM-L6-v2`.
   - ChromaDB queries top-K matching media vectors via cosine distance:
     $$\text{similarity} = \max(0, 1 - \text{cosine\_distance}) \times 100\%$$
   - Query tags/keywords are extracted using regex + vocabulary intersection to display overlapping semantic pills on cards.
2. **Personalized Feed Rows:**
   - **"Picked for Your Ride":** Top-K cosine similarity matches against `user.taste_vector` excluding already watched items.
   - **"Trending Movies, Series & Anime":** High engagement / popularity weighted.
   - **"Hidden Gems":** Items with vote average $\ge 8.0$ and vote count between 500 and 5,000.
3. **Shared Ride (Watch-Together Blend):**
   - Mode for two users watching together (e.g., Rider A and Rider B).
   - Generates a composite blend vector:
     $$\vec{V}_{\text{blend}} = \frac{\alpha \vec{V}_A + \beta \vec{V}_B}{\|\alpha \vec{V}_A + \beta \vec{V}_B\|_2}$$
   - Penalizes items belonging to genres explicitly disliked by either rider.

### 5.3 AI Watchlist Optimizer: "Plan My Ride"
- Users add candidate titles to their personal watchlist.
- User opens "Plan My Ride" and specifies:
  - **Time Budget:** e.g., 45 minutes (Single Episode), 2 hours (Feature Film), 5+ hours (Weekend Binge).
  - **Vibe / Mood:** e.g., *"Mindless relaxation"*, *"Intense brain burner"*, *"Inspiring true story"*.
- Backend algorithm:
  1. Filters watchlist items matching runtime / episode constraints ($T_{\text{item}} \le T_{\text{budget}}$).
  2. Embeds the target vibe.
  3. Computes multi-objective score:
     $$\text{Score} = w_1 \cdot \text{sim}(\vec{V}_{\text{vibe}}, \vec{V}_{\text{item}}) + w_2 \cdot \text{sim}(\vec{V}_{\text{taste}}, \vec{V}_{\text{item}}) + w_3 \cdot \text{rating\_norm}$$
  4. Returns the optimal watch schedule package.

### 5.4 Media Detail Pages, AI Reviews & Episode Discussions
1. **Media Overview:**
   - Backdrop hero, HD poster, synopsis, content rating, genres, runtime, release date, cast list, and embedded YouTube trailer.
   - Season and Episode dropdown selector for Series and Anime.
2. **Episode Rating & Sentiment Curve:**
   - Interactive dual-axis chart plotting community episode ratings (1-10) against average discussion NLP sentiment (-1.0 to +1.0) per episode.
   - Reveals trajectory of seasons (e.g., peak episodes, season finale satisfaction).
3. **AI Spoiler Shield & Episode Gate:**
   - Reviews and discussion comments are processed upon submission through a lightweight sequence classifier pipeline.
   - If `spoiler_probability > 0.65`, `is_spoiler: true` is persisted.
   - Frontend applies CSS blur (`filter: blur(8px)`) with a click-to-unveil overlay badge: *"⚠️ Warning: Contains Spoiler (Click to reveal)"*.
   - **Episode Gate:** Threads tagged with Season/Episode (e.g., S02E08) display warning badges if user's current progress is below that episode.
4. **Aspect Sentiment Bars:**
   - Reviews are scored across four dimensions:
     1. **Story / Plot**
     2. **Acting / Voice Acting**
     3. **Cinematography / Animation**
     4. **Pacing**
   - Displayed as visual percentage bars (0% to 100% positive).
5. **Dynamic Taste Learning:**
   - When a user submits a review with rating $\ge 4/5$ (or $\ge 8/10$), the backend triggers a taste vector update:
     $$\vec{V}_{\text{new}} = \text{normalize}\left((1 - \eta) \vec{V}_{\text{current}} + \eta \vec{V}_{\text{reviewed\_media}}\right)$$
   - Where $\eta = 0.15$ (learning rate), continuously refining the user's recommendations.

### 5.5 Offline Evaluation Suite (`backend/app/ml/evaluate.py`)
- Independent benchmark suite validating recommendation quality without external calls.
- Dataset: Curated ground-truth interaction matrix across 50 simulated user taste profiles.
- Compares:
  1. **Baseline Model:** Simple Genre Jaccard Overlap + TMDB Popularity.
  2. **Cinema Taxi Semantic Model:** 384-dim `all-MiniLM-L6-v2` Cosine Similarity.
- Metrics measured:
  - **Precision@10:** Ratio of recommended items that are relevant in the top 10.
  - **Recall@10:** Proportion of total relevant items retrieved in top 10.
  - **NDCG@10:** Normalized Discounted Cumulative Gain accounting for position discount.
- Target Benchmark: Semantic model must demonstrate $\ge 25\%$ uplift in NDCG@10 over baseline.

---

## 6. Database Schema & Data Models

### 6.1 MongoDB Collections

#### `users`
```json
{
  "_id": "ObjectId",
  "email": "rider@cinemataxi.local",
  "hashed_password": "string",
  "name": "Jane Rider",
  "avatar_url": "string",
  "is_demo": false,
  "taste_vector": [384 floats],
  "onboarding_completed": true,
  "created_at": "ISO-8601"
}
```

#### `media`
```json
{
  "_id": "ObjectId",
  "tmdb_id": 157336,
  "media_type": "movie | series | anime",
  "title": "Interstellar",
  "original_title": "Interstellar",
  "overview": "The adventures of a group of explorers...",
  "release_date": "2014-11-05",
  "poster_path": "/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg",
  "backdrop_path": "/xJHokMbljvjADYdit5fK5VQsXEG.jpg",
  "genres": ["Adventure", "Drama", "Science Fiction"],
  "runtime_minutes": 169,
  "vote_average": 8.4,
  "vote_count": 34500,
  "trailer_youtube_key": "zSWdZVtXT7E",
  "cast": [{"name": "Matthew McConaughey", "character": "Cooper", "profile_path": "..."}],
  "seasons": [],
  "has_embedding": true
}
```

#### `reviews`
```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId",
  "media_id": "ObjectId",
  "rating": 9,
  "review_text": "Exceptional visual storytelling and Hans Zimmer score...",
  "is_spoiler": false,
  "spoiler_score": 0.08,
  "aspect_sentiments": {
    "story": 0.92,
    "acting": 0.88,
    "cinematography": 0.98,
    "pacing": 0.74
  },
  "created_at": "ISO-8601"
}
```

#### `discussions`
```json
{
  "_id": "ObjectId",
  "media_id": "ObjectId",
  "season_number": 1,
  "episode_number": 9,
  "user_id": "ObjectId",
  "title": "That finale twist was unreal!",
  "content": "When character X reveals the key...",
  "is_spoiler": true,
  "sentiment_score": 0.85,
  "created_at": "ISO-8601"
}
```

#### `watchlists`
```json
{
  "_id": "ObjectId",
  "user_id": "ObjectId",
  "media_id": "ObjectId",
  "status": "want_to_watch | watching | watched",
  "progress_season": 1,
  "progress_episode": 5,
  "added_at": "ISO-8601",
  "updated_at": "ISO-8601"
}
```

### 6.2 ChromaDB Collections
- **Collection Name:** `cinema_taxi_media`
- **Embedding Dimensions:** 384 (`all-MiniLM-L6-v2`)
- **Metadata Fields:** `id`, `tmdb_id`, `media_type`, `title`, `genres`, `vote_average`, `runtime_minutes`
- **Distance Metric:** `cosine`

---

## 7. API Architecture

### 7.1 Authentication & Profile
- `POST /api/v1/auth/signup` - Register new user
- `POST /api/v1/auth/login` - Authenticate & obtain JWT
- `POST /api/v1/auth/demo` - Instant login to calibrated demo rider
- `GET /api/v1/auth/me` - Current user profile & taste vector summary
- `POST /api/v1/onboarding/complete` - Save 5-pick onboarding & generate initial taste vector

### 7.2 Catalog & Recommendations
- `GET /api/v1/media` - Filtered catalog list (category, genre, page)
- `GET /api/v1/media/{id}` - Full media details with trailer and cast
- `GET /api/v1/recommendations/home` - Personalized rows: Picked for You, Trending, Hidden Gems
- `POST /api/v1/recommendations/mood-search` - Natural-language query semantic search
- `POST /api/v1/recommendations/shared-ride` - Blend 2 users' taste vectors for watch-together recommendations

### 7.3 Watchlist & Optimizer
- `GET /api/v1/watchlist` - Current user's watchlist with progress
- `POST /api/v1/watchlist` - Add or update watchlist item
- `DELETE /api/v1/watchlist/{media_id}` - Remove item from watchlist
- `POST /api/v1/watchlist/optimize` - "Plan My Ride" time & mood budget optimization

### 7.4 Reviews, Discussions & Episode Curves
- `GET /api/v1/media/{id}/reviews` - Reviews with aspect sentiment breakdown
- `POST /api/v1/media/{id}/reviews` - Submit review with auto-spoiler check and dynamic taste update
- `GET /api/v1/media/{id}/discussions` - Episode-specific discussion threads
- `POST /api/v1/media/{id}/discussions` - Create discussion post with spoiler detection
- `GET /api/v1/media/{id}/episode-curve` - Community ratings & sentiment curve data points per episode

### 7.5 ML Evaluation
- `GET /api/v1/ml/evaluate` - Triggers or fetches latest offline evaluation metrics report

---

## 8. Resilience & Offline-First Strategy
To eliminate dependency on live TMDB API uptime and avoid API rate limits:
1. **`backend/seed_cache.json`:** A curated repository of 120+ top-rated items (40 Movies, 40 TV Series, 40 Anime) with synopses, cast, episode info, and pre-computed embeddings.
2. **Auto-fallback:** If TMDB API is absent or credentials are empty, backend switches seamlessly to local `seed_cache.json` without failing.
3. **Database Seeder (`backend/app/db/seed.py`):** Automatically initializes MongoDB and ChromaDB with the seed cache on first boot.

---

## 9. Security & Production Quality Rules
- Password hashing using bcrypt.
- JWT tokens with standard expiration (`ACCESS_TOKEN_EXPIRE_MINUTES = 1440`).
- CORS configured for Next.js development and production origins.
- Input validation on all endpoints with Pydantic v2 schemas.
- Safe CPU thread allocation for PyTorch/Hugging Face models (`torch.set_num_threads(4)`).
