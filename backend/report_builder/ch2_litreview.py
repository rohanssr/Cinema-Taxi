"""
Chapter 2: Literature Review
"""

CH2_MD = """# Chapter 2: Literature Review

## 2.1 Existing Research & Theoretical Foundations

Recommendation systems and semantic retrieval have been extensive subjects of academic research, evolving from heuristic rule-based systems to deep neural networks and transformer embeddings.

### 2.1.1 Collaborative Filtering & Matrix Factorization
The seminal work of Koren, Bell, and Volinsky (2009) during the Netflix Prize competition demonstrated that Matrix Factorization (MF) techniques, particularly Singular Value Decomposition (SVD) and Alternating Least Squares (ALS), effectively model latent user-item interaction matrices. Modern extensions, such as Neural Collaborative Filtering (NCF) proposed by He et al. (2017), replace linear dot products with multi-layer perceptrons (MLP) to capture non-linear relationships.

*Limitations:* Despite their high accuracy in closed benchmark environments, collaborative filtering systems suffer from two fatal limitations in practical deployment:
1. **The Cold-Start Dilemma:** New media items (fresh theatrical releases) or new users cannot be recommended until substantial interaction data is accumulated.
2. **Textual Blindness:** Collaborative models treat items as opaque categorical identifiers (IDs), completely ignoring the linguistic, thematic, and stylistic narratives described in textual synopses.

### 2.1.2 Content-Based Filtering & Lexical Retrieval Baselines
Content-based filtering historically employed information retrieval (IR) scoring algorithms such as Term Frequency-Inverse Document Frequency (TF-IDF; Salton & McGill, 1983) and Okapi BM25 (Robertson & Zaragoza, 2009). These systems represent documents as sparse vector spaces of word frequencies.

*Limitations:* Lexical techniques suffer from the *vocabulary mismatch problem*. If a query contains the word *"melancholic"*, but a film synopsis uses the word *"sorrowful"* or *"depressive"*, lexical matching scores the document with zero overlap. Furthermore, TF-IDF cannot comprehend syntactic structure, phrase negation, or contextual semantic tropes.

### 2.1.3 Dense Sentence Embeddings & Sentence-BERT (SBERT)
To bridge the lexical semantic divide, Reimers and Gurevych (2019) introduced **Sentence-BERT (SBERT)**, modifying pre-trained BERT networks (Devlin et al., 2018) using siamese and triplet network structures to derive semantically meaningful sentence embeddings that can be compared via cosine similarity.

Building upon SBERT, Wang et al. (2020) proposed **MiniLM**, employing deep self-attention distillation from teacher models (BERT-base) into compact student networks. The `all-MiniLM-L6-v2` architecture achieves 99% of the semantic retrieval accuracy of 12-layer BERT models while operating at more than 5 times the inference speed and consuming less than 120 MB of RAM, making it exceptionally well-suited for high-throughput, low-latency CPU inference.

### 2.1.4 Approximate Nearest Neighbor (ANN) Search with HNSW
Locating the top-$K$ nearest semantic vectors in high-dimensional space (e.g., $D = 384$) using exhaustive brute-force search exhibits $\\mathcal{O}(N \\cdot D)$ computational complexity, which degrades as catalog size $N$ expands. Malkov and Yashunin (2018) developed the **Hierarchical Navigable Small World (HNSW)** graph structure. By constructing a multi-layer graph where lower layers contain high-density local connections and upper layers provide long-range traversal skips, HNSW achieves sub-millisecond approximate nearest neighbor search with logarithmic $\\mathcal{O}(\\log N)$ time complexity.

### 2.1.5 Aspect-Based Sentiment Analysis & Spoiler Detection
Aspect-Based Sentiment Analysis (ABSA; Pontiki et al., 2016) decomposes raw review text into targeted evaluations of distinct attributes. In film critique, evaluating a film holistically often obscures specific strengths (e.g., exceptional cinematography despite a lackluster narrative). Furthermore, automated spoiler identification in user reviews (Wan et al., 2019) has demonstrated that narrative disclosures concentrate around specific pivotal keywords and conclusion-oriented syntactic markers.

---

## 2.2 Research Gaps & Proposed Solutions

A systematic evaluation of prominent commercial platforms and academic recommendation architectures reveals critical operational gaps:

| Feature / Capability | Commercial OTT (Netflix, Prime) | Catalog Platforms (IMDb, TMDB) | Cinema Social (Letterboxd) | **Cinema Taxi (Proposed Architecture)** |
| :--- | :--- | :--- | :--- | :--- |
| **Search Paradigm** | Lexical / Exact metadata | Keyword & genre taxonomy | Tag & director filtering | **384-Dim Dense Semantic Mood & Vibe Search** |
| **Catalog Scope** | Proprietary silo only | Comprehensive global | Movies only (no TV/anime) | **Unified Movies, TV/Web Series & Japanese Anime** |
| **Time-Budget Scheduling** | None (endless feed) | None | None | **Dynamic 0/1 Knapsack "Plan My Ride" Optimizer** |
| **Group Consensus** | Teleparty (chat only) | None | None | **Euclidean Vector Centroid Blending ("Shared Ride")** |
| **Spoiler Protection** | None | Manual community flag | Manual spoiler tag | **Automated NLP Spoiler Shield with Reveal Toggle** |
| **Review Granularity** | Star / Thumbs rating | 10-point scalar score | Unstructured text | **Aspect-Based Sentiment (Story, Acting, Visuals, Pacing)** |
| **Episode Tracking** | Internal auto-play | Static episode list | None | **Episode Rating & Sentiment Curve + Progress Gating** |
| **OTT Redirection** | Internal player only | Generic JustWatch text | Affiliate watch links | **Direct OTT Deep-Links to Search/Watch Targets** |

Cinema Taxi addresses every documented limitation by unifying dense transformer embeddings, dynamic programming, aspect NLP, and direct OTT routing into a modular, production-ready framework.
"""
