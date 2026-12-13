"""Opportunity loading and filtering."""
import pandas as pd

COLS = ["id", "title", "organisation", "industry", "location", "type", "experience_level", "min_education",
        "description", "required_skills", "requirements", "closing_date", "application_link", "is_demo"]


def load_opportunities(path):
    try:
        df = pd.read_csv(path, dtype=str).fillna("")
    except Exception:
        return pd.DataFrame(columns=COLS + ["status"])
    for c in COLS:
        if c not in df:
            df[c] = ""
    df["closing_dt"] = pd.to_datetime(df["closing_date"], errors="coerce")
    today = pd.Timestamp.today().normalize()
    df["status"] = df["closing_dt"].apply(lambda d: "Open" if pd.isna(d) or d >= today else "Closed")
    df["is_demo"] = df["is_demo"].str.lower().eq("true")
    return df


def apply_filters(df, industry=(), location=(), otype=(), level=(), status=(), closing_before=None):
    if df.empty:
        return df
    for col, vals in (("industry", industry), ("location", location), ("type", otype),
                      ("experience_level", level), ("status", status)):
        if vals:
            df = df[df[col].isin(vals)]
    if closing_before is not None:
        df = df[df["closing_dt"].isna() | (df["closing_dt"] <= pd.Timestamp(closing_before))]
    return df
