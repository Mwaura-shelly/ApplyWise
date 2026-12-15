"""Keyword matching between profile terms and opportunity skills."""

import re


def _norm(text):
    """Normalize text for consistent comparison."""
    return re.sub(r"\s+", " ", str(text).lower().strip())


def split_skills(raw):
    """Split semicolon-separated opportunity skills."""
    return [_norm(skill) for skill in str(raw).split(";") if skill.strip()]


def _contains_skill(skill, text):
    """Check whether a skill appears as a complete term, not part of another word."""
    pattern = (
        r"(?<![a-z0-9])"
        + re.escape(skill)
        + r"(?![a-z0-9])"
    )

    return bool(re.search(pattern, text))


def keyword_match(profile_skills, required):
    """
    Compare applicant skills with opportunity requirements.

    Returns:
        score: value between 0 and 1
        matched: skills supported by the profile
        missing: skills not found in the profile
    """

    profile_text = " ".join(_norm(skill) for skill in profile_skills)

    matched = [
        skill for skill in required
        if _contains_skill(_norm(skill), profile_text)
    ]

    missing = [
        skill for skill in required
        if skill not in matched
    ]

    score = len(matched) / len(required) if required else 0.0

    return score, matched, missing