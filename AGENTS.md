# Cinema Taxi — Agent Operating Guidelines & System Architecture

## 1. Introduction & Mission
This document establishes the architecture rules, project layout, development conventions, and operational workflows for AI agents and human engineers building **Cinema Taxi**.

Every contributor must adhere to these standards to ensure modularity, CPU-friendliness, type safety, and seamless UX across the stack.

---

## 2. Workspace & Directory Layout

The repository is organized as a clean full-stack monorepo:

```
e:\cinema-texi\
├── PROJECT_SPEC.md              # Detailed project specifications and data schemas
├── AGENTS.md                    # Operating guidelines and developer protocols
├── .env.example                 # Root environment template
│
├── backend/                     # FastAPI Backend Application
│   ├── app/
│   │   ├── main.py              # Application entrypoint, CORS, lifespan startup
│   │   ├── config.py            # Pydantic v2 Settings (environment loader)
│   │   ├── api/
│   │   │   ├── v1/
│   │   │   │   ├── auth.py              # Signup, login, demo ride, profile
│   │   │   │   ├── onboarding.py        # 5-pick onboarding & taste init
│   │   │   │   ├── media.py             # Media catalog, details, categories
│   │   │   │   ├── recommendations.py   # Mood search, home rows, shared ride
│   │   │   │   ├── watchlist.py         # Watchlist CRUD & "Plan My Ride" optimizer
│   │   │   │   ├── reviews.py           # Reviews, aspect sentiment, spoiler shield
│   │   │   │   ├── discussions.py       # Episode threads & episode gating
│   │   │   │   └── curve.py             # Episode rating & sentiment curve
│   │   ├── db/
│   │   │   ├── mongodb.py       # Motor async client lifecycle
│   │   │   ├── chromadb.py      # ChromaDB client & vector collection wrappers
│   │   │   └── seed.py          # Database bootstrapper from seed_cache.json
│   │   ├── models/              # Pydantic schemas (Request/Response)
│   │   │   ├── user.py
│   │   │   ├── media.py
│   │   │   ├── review.py
│   │   │   └── watchlist.py
│   │   ├── ml/
│   │   │   ├── embeddings.py    # sentence-transformers all-MiniLM-L6-v2 CPU wrapper
│   │   │   ├── sentiment.py     # Aspect-based sentiment analysis
│   │   │   ├── spoiler.py       # Auto-spoiler detection pipeline
│   │   │   ├── optimizer.py     # Watchlist time/vibe knapsack ranking
│   │   │   └── evaluate.py      # Offline evaluation suite (P@10, R@10, NDCG@10)
│   │   └── services/
│   │       ├── tmdb_service.py  # TMDB API client with seed_cache fallback
│   │       └── auth_service.py  # JWT & bcrypt utilities
│   ├── tests/                   # Pytest test cases
│   ├── seed_cache.json          # Curated offline dataset (Movies, Series, Anime)
│   ├── requirements.txt         # Pinned backend dependencies
│   └── Dockerfile               # Production container definition
│
└── frontend/                    # Next.js App Router Application
    ├── public/                  # Static assets & icons
    ├── src/
    │   ├── app/
    │   │   ├── layout.tsx       # Root layout with ThemeProvider & suppressHydrationWarning
    │   │   ├── page.tsx         # Landing & Home feed
    │   │   ├── login/page.tsx   # Login + "1-Click Demo Ride" button
    │   │   ├── signup/page.tsx  # Registration
    │   │   ├── onboarding/page.tsx # 5-Pick taste initialization
    │   │   ├── mood-search/page.tsx # Mood search interface
    │   │   ├── shared-ride/page.tsx # Watch-together blend
    │   │   ├── watchlist/page.tsx   # Watchlist & "Plan My Ride" drawer
    │   │   └── media/[id]/page.tsx  # Detail view, reviews, episode curve
    │   ├── components/
    │   │   ├── layout/          # Navbar, Footer, CategoryPills, ThemeToggle
    │   │   ├── media/           # MediaCard, MediaGrid, TrailerModal
    │   │   ├── mood/            # MoodSearchBar, OverlapKeywords
    │   │   ├── watchlist/       # PlanMyRideModal, TimeSlider
    │   │   ├── reviews/         # ReviewCard, AspectBars, SpoilerOverlay
    │   │   └── charts/          # EpisodeCurveChart (ratings vs sentiment)
    │   ├── lib/
    │   │   ├── api.ts           # Axios/Fetch API client with auth interceptor
    │   │   ├── auth.ts          # Auth state helper & localStorage manager
    │   │   └── utils.ts         # Formatting, tailwind merge helper
    │   └── styles/
    │       └── globals.css      # Late-Night Noir & Daylight Matinee color tokens
    ├── tailwind.config.js       # Custom theme color extension
    ├── tsconfig.json
    └── package.json
```

---

## 3. Engineering Guidelines & Coding Standards

### 3.1 Backend & Machine Learning Standards
1. **CPU Efficiency is Paramount:**
   - Always load `sentence-transformers` and Hugging Face models using CPU execution with limited threads:
     ```python
     import torch
     torch.set_num_threads(4)
     ```
   - Model singletons: Never reload transformer models on every request. Load once into application memory on startup lifespan or as lazy-loaded singletons.
2. **Async Consistency:**
   - Every FastAPI route interacting with MongoDB must use Motor `await` calls.
   - Long-running ML operations (e.g. batch vectorization) must run inside `asyncio.to_thread()` or background tasks to prevent blocking the ASGI event loop.
3. **Resilient Seeding:**
   - TMDB API calls must be wrapped with timeouts and try-catch blocks.
   - If TMDB rate-limits or the API key is invalid/missing, the backend must immediately fallback to `seed_cache.json` without throwing 500 errors to the client.

### 3.2 Frontend & UI Standards
1. **Theme Hydration Safety:**
   - Root `<html>` in `src/app/layout.tsx` must include `suppressHydrationWarning`.
   - Never render time-dependent or client-storage-dependent DOM conditionally without mounting checks (`const [mounted, setMounted] = useState(false)`).
2. **Color Palette Adherence:**
   - Respect the **Late-Night Noir** (`#0B0D12` / `#14171F` / `#F59E0B`) and **Daylight Matinee** (`#F8FAFC` / `#FFFFFF` / `#D97706`) palette.
   - No generic blue or purple default button styles; use taxi amber accents and clean slate borders.
3. **Responsive & Mobile-Ready:**
   - Grid layouts must gracefully scale: 2 columns on mobile, 4 on tablet, 5-6 on desktop.

---

## 4. Multi-Agent Role Specialization

When operating across agent swarms or subagents, duties are partitioned as follows:

| Role | Domain of Responsibility | Deliverables |
| :--- | :--- | :--- |
| **Backend & ML Architect** | FastAPI routes, Motor MongoDB integration, ChromaDB vectors, `all-MiniLM-L6-v2` embeddings, spoiler pipeline, aspect sentiment | `backend/app/` endpoints, Pydantic models, ML services |
| **Frontend & UI/UX Specialist**| Next.js App Router, Tailwind theme tokens, Lucide icons, interactive components, Recharts rating curve | `frontend/src/` pages, responsive components, theme toggle |
| **Data & Seeding Specialist** | TMDB integration, `seed_cache.json` curation (Movies, TV, Anime), anime categorization tagger | `seed_cache.json`, seed scripts, test fixtures |
| **QA & Evaluation Engineer** | Offline evaluation script (`evaluate.py`), Precision/Recall/NDCG benchmarks, integration tests | `backend/app/ml/evaluate.py`, tests, verification runs |

---

## 5. Development Protocols & Verification Checklist

Before marking any milestone or feature complete:
- [ ] Backend runs without error on `http://localhost:8000/docs`.
- [ ] Database seeder populates at least 100 media records across Movies, Series, and Anime.
- [ ] 1-Click Demo Ride logs in instantly with pre-calibrated preferences.
- [ ] Mood Search returns semantic similarity % and overlapping keyword pills.
- [ ] Spoiler Shield blurs flagged reviews with interactive unveil toggle.
- [ ] Episode Curve chart renders ratings and sentiment curves across episodes.
- [ ] "Plan My Ride" filters and ranks items within user's time budget.
- [ ] Offline evaluation script (`python backend/app/ml/evaluate.py`) computes Precision@10, Recall@10, and NDCG@10 successfully.
- [ ] No unhandled hydration errors or React rendering warnings in the browser console.

---

## 6. Prohibited Anti-Patterns (Strict Don'ts)
- ❌ **Do NOT require GPU/CUDA:** All models must run smoothly on standard multi-core CPUs.
- ❌ **Do NOT leave endpoints unprotected against missing TMDB keys:** Always provide the `seed_cache.json` fallback.
- ❌ **Do NOT trigger synchronous blocking calls:** Do not execute heavy file I/O or model inference directly in the async request loop.
- ❌ **Do NOT omit anime tagging:** Anime must be explicitly distinguished from general animation via genre ID 16 and Japanese origin.
- ❌ **Do NOT write placeholder mock data in final services:** Real embeddings and actual cosine similarity must power the recommendation engine.
