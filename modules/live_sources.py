"""Live opportunity sources (free public APIs, standard library only)."""
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime

import pandas as pd

from .cv_parser import SKILLS

COLUMNS = ["id", "title", "organisation", "industry", "location", "type", "experience_level", "min_education",
           "description", "required_skills", "requirements", "closing_date", "application_link", "is_demo",
           "source", "closing_dt", "status"]
HEADERS = {"User-Agent": "ApplyWise-student-project/1.0"}


def _get_json(url, timeout=15):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _plain(html):
    text = re.sub(r"<[^>]+>", " ", str(html or ""))
    text = re.sub(r"&nbsp;|&amp;|&#\d+;", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _skills_in(text, tags=()):
    low = text.lower()
    found = [s for s in SKILLS if re.search(rf"(?<![\w+#]){re.escape(s)}(?![\w+#])", low)]
    extra = [str(t).lower() for t in tags if 1 < len(str(t)) < 30]
    return ";".join(list(dict.fromkeys(found + extra))[:10])


def _type(raw):
    raw = str(raw or "").lower().replace("_", " ").replace("-", " ")
    if "intern" in raw:
        return "Internship"
    if "apprentice" in raw:
        return "Apprenticeship"
    if "part" in raw:
        return "Part-time"
    if "contract" in raw or "freelance" in raw:
        return "Contract"
    return "Full-time" if "full" in raw else "Job"


def _row(source, jid, title, org, industry, location, jtype, desc, link, posted, tags=()):
    text = _plain(desc)
    return {"id": f"{source}-{jid}", "title": _plain(title), "organisation": _plain(org),
            "industry": _plain(industry) or "Not stated", "location": _plain(location) or "Not stated",
            "type": _type(jtype), "experience_level": "Not stated", "min_education": "",
            "description": text[:1500], "required_skills": _skills_in(text + " " + str(title), tags),
            "requirements": "Not parsed from the listing. Read the full posting before applying.",
            "closing_date": "", "application_link": link or "", "is_demo": False,
            "source": source, "posted": str(posted or "")[:10]}


def fetch_remotive(query="", limit=60):
    url = "https://remotive.com/api/remote-jobs?limit=%d" % limit
    if query.strip():
        url += "&search=" + urllib.parse.quote(query.strip())
    jobs = _get_json(url).get("jobs", [])
    return [_row("Remotive", j.get("id"), j.get("title"), j.get("company_name"), j.get("category"),
                 j.get("candidate_required_location") or "Remote", j.get("job_type"),
                 j.get("description"), j.get("url"), j.get("publication_date"), j.get("tags") or [])
            for j in jobs]


def fetch_arbeitnow(query="", limit=60):
    data = _get_json("https://www.arbeitnow.com/api/job-board-api").get("data", [])
    words = re.findall(r"[a-z]{3,}", query.lower())
    out = []
    for j in data:
        blob = f"{j.get('title', '')} {j.get('description', '')} {' '.join(j.get('tags') or [])}".lower()
        if words and not any(w in blob for w in words):
            continue
        posted = j.get("created_at")
        if isinstance(posted, (int, float)):
            posted = datetime.fromtimestamp(posted).strftime("%Y-%m-%d")
        out.append(_row("Arbeitnow", j.get("slug"), j.get("title"), j.get("company_name"),
                        (j.get("tags") or ["Not stated"])[0],
                        j.get("location") or ("Remote" if j.get("remote") else ""),
                        " ".join(j.get("job_types") or []), j.get("description"),
                        j.get("url"), posted, j.get("tags") or []))
        if len(out) >= limit:
            break
    return out


def load_live(query=""):
    """Return (DataFrame, list of warnings). Never raises."""
    rows, warnings = [], []
    for name, fn in (("Remotive", fetch_remotive), ("Arbeitnow", fetch_arbeitnow)):
        try:
            rows += fn(query)
        except Exception as e:
            warnings.append(f"{name} could not be reached ({type(e).__name__}).")
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=COLUMNS), warnings
    df["closing_dt"] = pd.NaT
    df["status"] = "Open"
    return df.drop_duplicates(subset=["title", "organisation"]).reset_index(drop=True), warnings