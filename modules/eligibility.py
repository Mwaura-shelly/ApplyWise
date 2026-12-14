"""Eligibility assessment: separates verified evidence from unverified requirements."""
from .profile import EDU_RANK


def assess(profile, opp):
    confirmed, unverified = [], []
    need = str(opp.get("min_education", "")).strip()
    have = profile.get("education_level", "")
    if need in ("", "nan"):
        unverified.append("Education requirement is not stated in this listing")
    elif need == "None":
        confirmed.append("No minimum education level listed")
    elif not have:
        unverified.append(f"Minimum education ({need}) - your education level is missing")
    elif EDU_RANK.get(have, 0) >= EDU_RANK.get(need, 0):
        confirmed.append(f"Education level on your profile ({have}) meets the listed minimum ({need})")
    else:
        unverified.append(f"Listed minimum is {need}; your profile shows {have}")
    unverified.append(f"Stated requirement not verified by ApplyWise: {opp.get('requirements', '')}")
    return {"confirmed": confirmed, "unverified": unverified}