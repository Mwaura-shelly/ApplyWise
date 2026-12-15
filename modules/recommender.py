"""Combines keyword, semantic and profile-fit signals into explainable rankings."""
import re

import pandas as pd

from .eligibility import assess
from .explainer import explain, requirement_evidence
from .keyword_matcher import keyword_match, split_skills
from .profile import EDU_RANK, to_text
from .semantic_matcher import semantic_scores

W_KEYWORD, W_SEMANTIC, W_FIT = 0.45, 0.35, 0.20   # weighted-score weights (sum to 1)
RRF_K = 60                                         # reciprocal rank fusion constant
METHODS = ["Weighted score", "Rank fusion (keyword + semantic)"]


def _tokens(text):
    return set(re.findall(r"[a-z]{4,}", str(text).lower()))


def _fit(profile, opp):
    blob = _tokens(f"{opp.get('title', '')} {opp.get('industry', '')} "
                   f"{opp.get('description', '')} {opp.get('requirements', '')}")
    field_hit = bool(_tokens(profile.get("field_of_study", "")) & blob)
    interests = [i for i in profile.get("interests", []) if _tokens(i) & blob]
    have = EDU_RANK.get(profile.get("education_level", ""), 0)
    need = str(opp.get("min_education", "")).strip()
    level_ok = (not profile.get("education_level") or need in ("", "nan")
                or have >= EDU_RANK.get(need, 0))
    return 0.5 * field_hit + 0.3 * min(1, len(interests)) + 0.2 * level_ok, field_hit, interests


def recommend(profile, opps, method=METHODS[0]):
    """Return (ranked DataFrame, semantic method name). Empty frame if nothing to rank."""
    if opps is None or opps.empty:
        return pd.DataFrame(), "none"
    texts = (opps["title"].astype(str) + " " + opps["industry"].astype(str) + " "
             + opps["description"].astype(str) + " "
             + opps["required_skills"].astype(str).str.replace(";", " ")).tolist()
    semantic, sem_method = semantic_scores(to_text(profile), texts)

    rows = []
    for (_, opp), sem in zip(opps.iterrows(), semantic):
        required = split_skills(opp.get("required_skills", ""))
        kw, matched, missing = keyword_match(profile.get("skills", []), required)
        fit, field_hit, interests = _fit(profile, opp)
        if required:
            total = W_KEYWORD * kw + W_SEMANTIC * sem + W_FIT * fit
        else:  # no listed skills (common for live listings): rebalance the other two signals
            total = (W_SEMANTIC * sem + W_FIT * fit) / (W_SEMANTIC + W_FIT)
        row = opp.to_dict()
        row.update(score=round(100 * total), kw_score=kw, sem_score=float(sem), matched=matched,
                   missing=missing, elig=assess(profile, opp),
                   evidence=requirement_evidence(profile, required),
                   why=explain(profile, opp, matched, missing, field_hit, interests, sem))
        rows.append(row)

    df = pd.DataFrame(rows)
    df["kw_rank"] = df["kw_score"].rank(ascending=False, method="min").astype(int)
    df["sem_rank"] = df["sem_score"].rank(ascending=False, method="min").astype(int)
    df["rrf"] = 1 / (RRF_K + df["kw_rank"]) + 1 / (RRF_K + df["sem_rank"])
    if str(method).startswith("Rank fusion"):
        df = df.sort_values(["rrf", "score"], ascending=False)
    else:
        df = df.sort_values("score", ascending=False)
    return df.reset_index(drop=True), sem_method