import math
import logging
from typing import List, Dict, Any, Set
import numpy as np

from app.ml.seed_vectors import load_seed_cache
from app.ml.embedder import encode_text, encode_media, cosine_similarity

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("cinema_taxi.evaluate")

# Simulated User Evaluation Profiles with Ground Truth Relevant Media IDs
TEST_PROFILES = [
    {
        "name": "Cyberpunk & Dark Sci-Fi Rider",
        "query": "dark cyberpunk sci-fi dystopian city with neon existential themes",
        "liked_genres": ["Science Fiction", "Cyberpunk", "Action"],
        "ground_truth_relevant": {
            "movie-335984",  # Blade Runner 2049
            "movie-603",     # The Matrix
            "anime-105248",  # Cyberpunk: Edgerunners
            "series-70523",  # Dark
            "series-115036", # Severance
            "movie-157336"   # Interstellar
        }
    },
    {
        "name": "Psychological Mind-Bender Rider",
        "query": "psychological mystery mind-bending plot twist cat and mouse thriller",
        "liked_genres": ["Mystery", "Psychological", "Thriller"],
        "ground_truth_relevant": {
            "movie-27205",   # Inception
            "anime-1535",    # Death Note
            "series-70523",  # Dark
            "series-115036", # Severance
            "anime-30984",   # Steins;Gate
            "movie-496243"   # Parasite
        }
    },
    {
        "name": "Intense Prestige Drama Rider",
        "query": "intense crime drama moral decay family struggle and corruption",
        "liked_genres": ["Drama", "Crime"],
        "ground_truth_relevant": {
            "series-1396",   # Breaking Bad
            "movie-155",     # The Dark Knight
            "movie-496243",  # Parasite
            "series-76479",  # Succession
            "series-87108"   # Chernobyl
        }
    },
    {
        "name": "Epic Anime & Action Rider",
        "query": "epic anime action high stakes emotional battles and sacrifice",
        "liked_genres": ["Animation", "Action", "Fantasy"],
        "ground_truth_relevant": {
            "anime-1429",    # Attack on Titan
            "anime-105248",  # Cyberpunk: Edgerunners
            "anime-31911",   # Fullmetal Alchemist: Brotherhood
            "movie-155",     # The Dark Knight
            "movie-24428"    # The Avengers
        }
    }
]


def baseline_genre_recommender(
    profile: Dict[str, Any],
    catalog: List[Dict[str, Any]],
    k: int = 10
) -> List[str]:
    """
    Baseline Recommender: Simple Jaccard Genre Overlap + Popularity/Rating.
    """
    liked_genres = set(g.lower() for g in profile["liked_genres"])
    scores = []

    for item in catalog:
        item_id = item["id"]
        item_genres = set(g.lower() for g in item.get("genres", []))
        
        # Jaccard overlap
        intersection = len(liked_genres & item_genres)
        union = len(liked_genres | item_genres) or 1
        jaccard = intersection / union

        # Normalize vote average (0 to 10 -> 0 to 1)
        vote_norm = float(item.get("vote_average", 5.0)) / 10.0
        
        # Combined baseline score
        score = (0.7 * jaccard) + (0.3 * vote_norm)
        scores.append((item_id, score))

    scores.sort(key=lambda x: x[1], reverse=True)
    return [item_id for item_id, _ in scores[:k]]


def semantic_recommender(
    profile: Dict[str, Any],
    catalog: List[Dict[str, Any]],
    item_vectors: Dict[str, List[float]],
    k: int = 10
) -> List[str]:
    """
    Cinema Taxi Semantic Recommender: 384-dim Cosine Similarity + Quality Weighting.
    """
    enriched_query = f"{profile['query']}. Preferred genres: {', '.join(profile.get('liked_genres', []))}"
    query_vec = encode_text(enriched_query)
    scores = []

    for item in catalog:
        item_id = item["id"]
        item_vec = item_vectors.get(item_id)
        if not item_vec:
            continue
        sim = cosine_similarity(query_vec, item_vec)
        # Normalize similarity from [-1, 1] to [0, 1]
        sim_norm = max(0.0, (sim + 1.0) / 2.0)
        vote_norm = float(item.get("vote_average", 5.0)) / 10.0

        # Blended ranking score
        score = (0.75 * sim_norm) + (0.25 * vote_norm)
        scores.append((item_id, score))

    scores.sort(key=lambda x: x[1], reverse=True)
    return [item_id for item_id, _ in scores[:k]]


def precision_at_k(retrieved: List[str], relevant: Set[str], k: int = 10) -> float:
    """Compute Precision@K."""
    if k <= 0:
        return 0.0
    top_k = retrieved[:k]
    hits = sum(1 for item in top_k if item in relevant)
    return hits / k


def recall_at_k(retrieved: List[str], relevant: Set[str], k: int = 10) -> float:
    """Compute Recall@K."""
    if not relevant:
        return 0.0
    top_k = retrieved[:k]
    hits = sum(1 for item in top_k if item in relevant)
    return hits / len(relevant)


def ndcg_at_k(retrieved: List[str], relevant: Set[str], k: int = 10) -> float:
    """Compute Normalized Discounted Cumulative Gain (NDCG@K)."""
    top_k = retrieved[:k]
    dcg = 0.0
    for i, item in enumerate(top_k):
        rel = 1.0 if item in relevant else 0.0
        dcg += (2.0**rel - 1.0) / math.log2(i + 2)

    # Ideal DCG
    ideal_hits = min(k, len(relevant))
    idcg = sum((2.0**1.0 - 1.0) / math.log2(i + 2) for i in range(ideal_hits))
    
    if idcg <= 0.0:
        return 0.0
    return dcg / idcg


def evaluate_models(k: int = 10) -> Dict[str, Any]:
    """
    Run offline evaluation benchmarking Cinema Taxi Semantic Embeddings
    against the Baseline Genre Overlap model.
    """
    catalog = load_seed_cache()
    if not catalog:
        raise ValueError("Seed catalog is empty. Run seed_vectors.py first.")

    # Pre-compute item embeddings
    item_vectors = {}
    for item in catalog:
        item_vectors[item["id"]] = encode_media(
            item.get("title", ""),
            item.get("overview", ""),
            item.get("genres", []),
            item.get("media_type", "movie")
        )

    base_p, base_r, base_ndcg = [], [], []
    sem_p, sem_r, sem_ndcg = [], [], []

    profile_reports = []

    for prof in TEST_PROFILES:
        rel_set = prof["ground_truth_relevant"]
        
        # 1. Baseline
        base_recs = baseline_genre_recommender(prof, catalog, k=k)
        bp = precision_at_k(base_recs, rel_set, k=k)
        br = recall_at_k(base_recs, rel_set, k=k)
        bndcg = ndcg_at_k(base_recs, rel_set, k=k)
        base_p.append(bp)
        base_r.append(br)
        base_ndcg.append(bndcg)

        # 2. Semantic
        sem_recs = semantic_recommender(prof, catalog, item_vectors, k=k)
        sp = precision_at_k(sem_recs, rel_set, k=k)
        sr = recall_at_k(sem_recs, rel_set, k=k)
        sndcg = ndcg_at_k(sem_recs, rel_set, k=k)
        sem_p.append(sp)
        sem_r.append(sr)
        sem_ndcg.append(sndcg)

        profile_reports.append({
            "profile": prof["name"],
            "baseline": {"p@k": bp, "r@k": br, "ndcg@k": bndcg},
            "semantic": {"p@k": sp, "r@k": sr, "ndcg@k": sndcg}
        })

    avg_base_p = float(np.mean(base_p))
    avg_base_r = float(np.mean(base_r))
    avg_base_ndcg = float(np.mean(base_ndcg))

    avg_sem_p = float(np.mean(sem_p))
    avg_sem_r = float(np.mean(sem_r))
    avg_sem_ndcg = float(np.mean(sem_ndcg))

    def uplift(sem, base):
        return round(((sem - base) / base * 100.0), 2) if base > 0 else 0.0

    summary = {
        "k": k,
        "num_profiles": len(TEST_PROFILES),
        "baseline": {
            "precision_at_k": round(avg_base_p, 4),
            "recall_at_k": round(avg_base_r, 4),
            "ndcg_at_k": round(avg_base_ndcg, 4)
        },
        "semantic": {
            "precision_at_k": round(avg_sem_p, 4),
            "recall_at_k": round(avg_sem_r, 4),
            "ndcg_at_k": round(avg_sem_ndcg, 4)
        },
        "uplift_percent": {
            "precision": uplift(avg_sem_p, avg_base_p),
            "recall": uplift(avg_sem_r, avg_base_r),
            "ndcg": uplift(avg_sem_ndcg, avg_base_ndcg)
        },
        "profile_breakdown": profile_reports
    }

    return summary


def print_evaluation_report(results: Dict[str, Any]):
    """Format and print evaluation results."""
    k = results["k"]
    base = results["baseline"]
    sem = results["semantic"]
    up = results["uplift_percent"]

    print("=" * 68)
    print(f"       CINEMA TAXI — OFFLINE RECOMMENDATION BENCHMARK (K={k})")
    print("=" * 68)
    print(f"{'Metric':<18} | {'Baseline (Genre)':<18} | {'Semantic AI':<14} | {'Uplift':<10}")
    print("-" * 68)
    print(f"{f'Precision@{k}':<18} | {base['precision_at_k']:<18.4f} | {sem['precision_at_k']:<14.4f} | {up['precision']:>+7.2f}%")
    print(f"{f'Recall@{k}':<18} | {base['recall_at_k']:<18.4f} | {sem['recall_at_k']:<14.4f} | {up['recall']:>+7.2f}%")
    print(f"{f'NDCG@{k}':<18} | {base['ndcg_at_k']:<18.4f} | {sem['ndcg_at_k']:<14.4f} | {up['ndcg']:>+7.2f}%")
    print("=" * 68)


if __name__ == "__main__":
    report = evaluate_models(k=10)
    print_evaluation_report(report)
