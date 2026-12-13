"""Combines keyword, semantic and profile-fit scores into an explainable ranking."""
import re
import pandas as pd
from .keyword_matcher import keyword_match, split_skills
from .semantic_matcher import semantic_scores
from .eligibility import assess
from .explainer import explain
from .profile import to_text, EDU_RANK

W_KEYWORD, W_SEMANTIC, W_FIT = 0.45, 0.35, 0.20
LEVEL_FOR = {"Student": 0, "Entry": 1, "Graduate": 2}


def _tokens(s):
    return {t for t in re.findall(r"[a-z]{4,}", str(s).lower())}


def _fit(profile, opp):
    blob = _tokens(f"{opp['title']} {opp['industry']} {opp['description']} {opp['requirements']}")
    field = _tokens(profile.get("field_of_study", ""))
    f_hit = bool(field & blob)
    ints = [i for i in profile.get("interests", []) if _tokens(i) & blob]
    have = EDU_RANK.get(profile.get("education_level", ""), 0)
    lvl_ok = not profile.get("education_level") or have >= EDU_RANK.get(opp["min_education"], 0)
    score = 0.5 * f_hit + 0.3 * min(1, len(ints)) + 0.2 * lvl_ok
    return score, f_hit, ints


def recommend(profile, opps):
    """Return (ranked DataFrame, semantic method). Empty frame if no data."""
    if opps is None or opps.empty:
        return pd.DataFrame(), "none"
    texts = (opps["title"] + " " + opps["industry"] + " " + opps["description"] + " "
             + opps["required_skills"].str.replace(";", " ")).tolist()
    sem, method = semantic_scores(to_text(profile), texts)
    rows = []
    for (_, opp), s in zip(opps.iterrows(), sem):
        req = split_skills(opp["required_skills"])
        kw, matched, missing = keyword_match(profile.get("skills", []), req)
        fit, f_hit, ints = _fit(profile, opp)
        total = round(100 * (W_KEYWORD * kw + W_SEMANTIC * s + W_FIT * fit))
        elig = assess(profile, opp)
        r = opp.to_dict()
        r.update(score=total, matched=matched, missing=missing, elig=elig,
                 why=explain(profile, opp, matched, missing, f_hit, ints, s))
        rows.append(r)
    out = pd.DataFrame(rows).sort_values("score", ascending=False).reset_index(drop=True)
    return out, method
