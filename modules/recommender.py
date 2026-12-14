"""Combines keyword, semantic and profile-fit scores into an explainable ranking."""
import re

import pandas as pd

from .eligibility import assess
from .explainer import explain
from .keyword_matcher import keyword_match, split_skills
from .profile import EDU_RANK, to_text
from .semantic_matcher import semantic_scores

# Score weights (they add up to 1.0)
W_KEYWORD, W_SEMANTIC, W_FIT = 0.45, 0.35, 0.20


def _tokens(text):
    """Lowercase words of 4+ letters, used for loose topic overlap."""
    return set(re.findall(r"[a-z]{4,}", str(text).lower()))


def _fit(profile, opp):
    """Profile-to-listing fit: field of study, career interests and education level.

    Returns (score between 0 and 1, field matched?, list of matched interests).
    """
    blob = _tokens(f"{opp.get('title', '')} {opp.get('industry', '')} "
                   f"{opp.get('description', '')} {opp.get('requirements', '')}")

    field_hit = bool(_tokens(profile.get("field_of_study", "")) & blob)
    interests = [i for i in profile.get("interests", []) if _tokens(i) & blob]

    have = EDU_RANK.get(profile.get("education_level", ""), 0)
    need = str(opp.get("min_education", "")).strip()
    level_ok = (not profile.get("education_level")
                or need in ("", "nan")
                or have >= EDU_RANK.get(need, 0))

    score = 0.5 * field_hit + 0.3 * min(1, len(interests)) + 0.2 * level_ok
    return score, field_hit, interests


def recommend(profile, opps):
    """Rank opportunities for a profile.

    Returns (DataFrame sorted by score, semantic method name).
    The DataFrame is empty when there is nothing to rank.
    """
    if opps is None or opps.empty:
        return pd.DataFrame(), "none"

    texts = (opps["title"].astype(str) + " " + opps["industry"].astype(str) + " "
             + opps["description"].astype(str) + " "
             + opps["required_skills"].astype(str).str.replace(";", " ")).tolist()
    semantic, method = semantic_scores(to_text(profile), texts)

    rows = []
    for (_, opp), sem in zip(opps.iterrows(), semantic):
        required = split_skills(opp.get("required_skills", ""))
        kw_score, matched, missing = keyword_match(profile.get("skills", []), required)
        fit_score, field_hit, interests = _fit(profile, opp)

        if required:
            total = W_KEYWORD * kw_score + W_SEMANTIC * sem + W_FIT * fit_score
        else:
            # No listed skills (common for live listings): rebalance the other two signals
            total = (W_SEMANTIC * sem + W_FIT * fit_score) / (W_SEMANTIC + W_FIT)

        row = opp.to_dict()
        row.update(
            score=round(100 * total),
            matched=matched,
            missing=missing,
            elig=assess(profile, opp),
            why=explain(profile, opp, matched, missing, field_hit, interests, sem),
        )
        rows.append(row)

    ranked = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)
    return ranked, method