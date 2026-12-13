"""Semantic similarity: Sentence Transformers if available, TF-IDF fallback."""
from functools import lru_cache
import numpy as np


@lru_cache(maxsize=1)
def _model():
    try:
        from sentence_transformers import SentenceTransformer
        return SentenceTransformer("all-MiniLM-L6-v2")
    except Exception:
        return None


def semantic_scores(profile_text, opp_texts):
    """Return (list of scores 0-1, method name)."""
    if not profile_text.strip() or not opp_texts:
        return [0.0] * len(opp_texts), "none"
    from sklearn.metrics.pairwise import cosine_similarity
    model = _model()
    if model is not None:
        try:
            emb = model.encode([profile_text] + list(opp_texts))
            sims = cosine_similarity(emb[:1], emb[1:])[0]
            return [float(np.clip(s / 0.6, 0, 1)) for s in sims], "Sentence Transformers"
        except Exception:
            pass
    from sklearn.feature_extraction.text import TfidfVectorizer
    vec = TfidfVectorizer(stop_words="english").fit([profile_text] + list(opp_texts))
    sims = cosine_similarity(vec.transform([profile_text]), vec.transform(opp_texts))[0]
    return [float(np.clip(s * 2.5, 0, 1)) for s in sims], "TF-IDF (fallback)"
