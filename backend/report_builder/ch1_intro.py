"""
Chapter 1: Introduction
"""

CH1_MD = """# Chapter 1: Introduction

## 1.1 Problem Statement

The global entertainment ecosystem has undergone a massive paradigm shift over the past decade, moving from scheduled linear broadcast television and physical media (DVD/Blu-ray) to distributed Over-The-Top (OTT) streaming platforms. While this transformation has democratized access to tens of thousands of cinematic works, television series, and animated productions, it has simultaneously introduced unprecedented cognitive friction for viewers worldwide.

Modern digital streaming consumers encounter five fundamental challenges:

1. **Ecosystem Fragmentation & Platform Silos:**
   Streaming rights are divided among isolated commercial platforms, including Netflix, Amazon Prime Video, Disney+ Hotstar, JioCinema, Crunchyroll, Apple TV+, SonyLIV, and ZEE5. A passenger seeking to watch a specific film or format must navigate disjointed catalogs, fragmented user interfaces, and separate subscription boundaries. There is no unified discovery layer that bridges Movies, Television Series, and Japanese Anime across streaming providers with direct deep-linking.

2. **Choice Overload & Decision Fatigue:**
   As formulated by psychologist Barry Schwartz in *The Paradox of Choice* (2004), an abundance of options beyond an individual's cognitive processing capacity induces paralysis rather than satisfaction. Recent empirical streaming telemetry indicates that the average consumer spends between 18 and 24 minutes browsing endless thumbnail carousels before either settling for a suboptimal re-watch or abandoning the session entirely.

3. **Inadequacy of Traditional Lexical & Taxonomy Search:**
   Conventional discovery engines rely upon strict relational database queries (SQL `WHERE` clauses) or inverted-index keyword matching (Elasticsearch / BM25). These systems function adequately when a user knows the exact title or actor name. However, they catastrophically fail when a user seeks atmospheric, conceptual, or mood-oriented cinema—such as *"rainy neo-noir psychological thrillers with existential anti-heroes and rainy neon streets"*. Because synopses rarely contain those exact keywords, lexical systems return zero results or irrelevant noise.

4. **Unshielded Spoilers in Social Critique:**
   Modern film enthusiasts rely on community reviews and episodic discussion threads to assess narrative quality. However, traditional forums and review aggregators expose viewers to major third-act plot twists, character deaths, and cliffhanger resolutions without intelligent redaction or progress awareness.

5. **Temporal & Collaborative Constraints:**
   Viewers frequently possess strict time budgets (e.g., an 80-minute train ride or a 45-minute lunch break) that traditional engines ignore, recommending 3-hour epics that cannot be finished in one sitting. Furthermore, when two or more individuals watch together, their taste profiles often clash, creating prolonged disagreement with no mathematical consensus mechanism.

---

## 1.2 Objectives

**Cinema Taxi** is engineered to resolve these challenges by developing an AI-native, CPU-optimized, end-to-end media discovery and recommendation platform. The primary engineering and scientific objectives of the project are:

1. **Unified Cross-Category Discovery:**
   Design and deploy a single discovery interface integrating global Movies, Television/Web Series, and Japanese Anime, complete with real-time OTT streaming provider resolution and direct watch deep-links.

2. **Dense Semantic Search via Transformer Embeddings:**
   Implement a 384-dimensional continuous vector space utilizing `sentence-transformers/all-MiniLM-L6-v2` and ChromaDB to enable natural-language mood, vibe, and narrative discovery that drastically outperforms keyword-based baselines.

3. **Automated NLP Spoiler Shield & Aspect Sentiment Analysis:**
   Construct an asynchronous natural language processing pipeline to score review texts, flag potential narrative disclosures with an interactive reveal shield, and extract aspect-level sentiment across four key cinematic pillars: *Story*, *Acting*, *Cinematography*, and *Pacing*.

4. **Dynamic 0/1 Knapsack Watchlist Scheduling ("Plan My Ride"):**
   Formulate viewing session curation as a bounded combinatorial optimization problem, employing dynamic programming to generate mathematically optimal viewing itineraries fitting a passenger's exact time budget.

5. **Multi-User Preference Centroid Blending ("Shared Ride"):**
   Develop a vector consensus algorithm that computes normalized Euclidean/cosine centroids across multiple rider taste profiles to eliminate group-watch decision paralysis.

6. **Episodic Progression Gating & Community Curve Tracking:**
   Implement progressive episode disclosure gating to prevent future narrative leakage and aggregate episode-level sentiment curves tracking viewer engagement throughout multi-season narratives.

---

## 1.3 Dataset Description

Cinema Taxi operates on a curated, high-density multimodal catalog stored locally in ChromaDB and persisted in `seed_cache.json` with dynamic live enrichment via The Movie Database (TMDB) API.

### 1.3.1 Catalog Composition & Exact Counts
The active Cinema Taxi catalog comprises **253 meticulously validated media titles** partitioned across three core entertainment formats:

- **Feature Films (Movies):** 107 titles (42.3%) spanning psychological thrillers (*Inception*, *Shutter Island*), science fiction (*Interstellar*, *Dune: Part Two*, *The Matrix*), crime dramas (*The Godfather*, *Pulp Fiction*), and modern cinema (*Oppenheimer*, *Godzilla Minus Zero*).
- **Television & Prestige Web Series:** 88 titles (34.8%) spanning serialized prestige television (*Breaking Bad*, *Chernobyl*, *Dark*, *Succession*, *The Wire*).
- **Japanese Anime:** 58 titles (22.9%) spanning critically acclaimed animated series and feature films (*Death Note*, *Attack on Titan*, *Spirited Away*, *Your Name*, *Cyberpunk: Edgerunners*, *Steins;Gate*).
- **Indian Cinema & Prestige Series:** Integrated within the global catalog are **14 premier Indian cinematic works** across Hindi, Telugu, Tamil, and Malayalam industries (*RRR*, *Tumbbad*, *Andhadhun*, *3 Idiots*, *Dangal*, *Maharaja*, *Vikram*, *Sacred Games*, *Mirzapur*, *The Family Man*, *Panchayat*, *Scam 1992*, *Farzi*, *Paatal Lok*).

### 1.3.2 Ingestion Schema
Every media item is normalized into a strict, validated schema prior to vectorization:

```json
{
  "id": "movie-27205",
  "tmdb_id": 27205,
  "media_type": "movie",
  "title": "Inception",
  "overview": "Cobb, a skilled thief who steals corporate secrets through dream-sharing technology, is given the inverse task of planting an idea into the mind of a CEO.",
  "genres": ["Action", "Science Fiction", "Adventure"],
  "release_date": "2010-07-15",
  "poster_path": "/oYuLEt3zVCKq57qu2F8dT7NIa6f.jpg",
  "backdrop_path": "/s3TBrRGB1iav7gFOCNx3H31MoES.jpg",
  "vote_average": 8.4,
  "vote_count": 35000,
  "runtime_minutes": 148,
  "trailer_youtube_key": "YoHD9XEInc0",
  "cast": [
    {"name": "Leonardo DiCaprio", "character": "Dom Cobb"},
    {"name": "Joseph Gordon-Levitt", "character": "Arthur"},
    {"name": "Elliot Page", "character": "Ariadne"}
  ]
}
```

### 1.3.3 Embedding Representation
Each record is serialized into a rich synthetic document combining title, format category, genre taxonomy, and narrative synopsis:
$$\\text{doc}_i = \\text{Title}_i \\oplus \\text{Format}_i \\oplus \\text{Genres}_i \\oplus \\text{Overview}_i$$
This text is projected into a dense **384-dimensional unit hypersphere** (\\mathbb{R}^{384}) using the distilled MiniLM transformer architecture, enabling lightning-fast cosine similarity comparisons across millions of candidate pairs in memory.
"""
