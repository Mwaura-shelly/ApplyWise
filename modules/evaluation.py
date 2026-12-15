"""Information-retrieval metrics for judging recommendation relevance."""
import math

import pandas as pd


def build_rankings(ranked):
    """Four rankings (lists of ids, best first) from one scored DataFrame."""
    return {
        "Keyword only": ranked.sort_values(["kw_rank", "id"])["id"].tolist(),
        "Semantic only": ranked.sort_values(["sem_rank", "id"])["id"].tolist(),
        "Rank fusion": ranked.sort_values(["rrf", "score"], ascending=False)["id"].tolist(),
        "Weighted score": ranked.sort_values("score", ascending=False)["id"].tolist(),
    }


def candidate_pool(rankings, k):
    pool = []
    for ids in rankings.values():
        for i in ids[:k]:
            if i not in pool:
                pool.append(i)
    return pool


def precision_at_k(ids, relevant, k):
    return sum(i in relevant for i in ids[:k]) / k if k else 0.0


def recall_at_k(ids, relevant, k):
    return sum(i in relevant for i in ids[:k]) / len(relevant) if relevant else 0.0


def ndcg_at_k(ids, relevant, k):
    dcg = sum(1 / math.log2(pos + 2) for pos, i in enumerate(ids[:k]) if i in relevant)
    ideal = sum(1 / math.log2(pos + 2) for pos in range(min(len(relevant), k)))
    return dcg / ideal if ideal else 0.0


def reciprocal_rank(ids, relevant):
    for pos, i in enumerate(ids, start=1):
        if i in relevant:
            return 1 / pos
    return 0.0


def evaluate(rankings, relevant, k):
    rows = [{"Ranking": name, f"Precision@{k}": precision_at_k(ids, relevant, k),
             f"Recall@{k}": recall_at_k(ids, relevant, k), f"NDCG@{k}": ndcg_at_k(ids, relevant, k),
             "MRR": reciprocal_rank(ids, relevant)} for name, ids in rankings.items()]
    return pd.DataFrame(rows).round(3)