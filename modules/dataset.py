"""Curated opportunity dataset: load, validate, extend and combine with live data."""
from pathlib import Path

import pandas as pd

from . import filters

TYPES = ["Internship", "Industrial Attachment", "Graduate Programme", "Entry-level Job", "Apprenticeship", "Traineeship"]
LEVELS = ["Student", "Entry", "Graduate"]
EDUS = ["None", "Certificate", "Diploma", "Bachelor", "Master", "PhD"]


def load_dataset(path):
    df = filters.load_opportunities(path)
    if df.empty:
        return df
    df["id"] = "ds-" + df["id"].astype(str)
    df["source"] = "Curated dataset"
    df["posted"] = ""
    return df


def add_record(path, rec):
    """Validate and append one record. Returns (ok, message)."""
    for key in ("title", "organisation", "industry", "location", "description"):
        if not str(rec.get(key, "")).strip():
            return False, f"Please fill in: {key}."
    closing = str(rec.get("closing_date", "")).strip()
    if closing and pd.isna(pd.to_datetime(closing, errors="coerce")):
        return False, "Closing date must look like 2027-03-31, or be left blank."
    skills = [s.strip().lower() for s in str(rec.get("required_skills", "")).replace(",", ";").split(";") if s.strip()]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 0:
        existing = pd.read_csv(path, dtype=str).fillna("")
    else:
        existing = pd.DataFrame(columns=filters.COLS)
    nums = pd.to_numeric(existing["id"], errors="coerce").dropna()
    new = {c: "" for c in filters.COLS}
    new.update({k: str(v).strip() for k, v in rec.items() if k in new})
    new["required_skills"] = ";".join(skills)
    new["id"] = str(int(nums.max()) + 1 if len(nums) else 1)
    new["is_demo"] = str(bool(rec.get("is_demo", False)))
    pd.concat([existing, pd.DataFrame([new])], ignore_index=True)[filters.COLS].to_csv(path, index=False)
    return True, "Record added to the dataset."


def combine(frames):
    frames = [f for f in frames if f is not None and not f.empty]
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True).drop_duplicates(subset="id").reset_index(drop=True)