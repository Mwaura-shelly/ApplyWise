"""Keyword matching between profile terms and opportunity skills."""
import re


def _norm(s):
    return re.sub(r"\s+", " ", str(s).lower().strip())


def split_skills(raw):
    return [_norm(x) for x in str(raw).split(";") if x.strip()]


def keyword_match(profile_skills, required):
    """Return (score 0-1, matched list, missing list)."""
    have = {_norm(s) for s in profile_skills}
    blob = " ".join(have)
    matched = [r for r in required if r in have or (len(r) > 3 and r in blob)]
    missing = [r for r in required if r not in matched]
    score = len(matched) / len(required) if required else 0.0
    return score, matched, missing
