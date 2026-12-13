"""Profile helpers: defaults, missing-field detection, text representation."""

LIST_FIELDS = ["skills", "experience", "projects", "certifications", "interests"]
EDU_LEVELS = ["", "Certificate", "Diploma", "Bachelor", "Master", "PhD"]
EDU_RANK = {"": 0, "None": 0, "Certificate": 1, "Diploma": 2, "Bachelor": 3, "Master": 4, "PhD": 5}
LABELS = {"name": "Full name", "education_level": "Education level", "field_of_study": "Field of study",
          "institution": "Institution", "skills": "Skills", "experience": "Work experience",
          "projects": "Projects", "certifications": "Certifications", "interests": "Career interests"}


def empty_profile(source="manual"):
    p = {k: "" for k in ("name", "education_level", "field_of_study", "institution", "email")}
    p.update({k: [] for k in LIST_FIELDS})
    p["source"] = source
    return p


def missing_fields(p):
    return [LABELS[k] for k in LABELS if not p.get(k)]


def completeness(p):
    return round(100 * (len(LABELS) - len(missing_fields(p))) / len(LABELS))


def is_usable(p):
    return bool(p and (p.get("skills") or p.get("field_of_study") or p.get("interests")))


def to_text(p):
    parts = [p.get("field_of_study", ""), p.get("education_level", "")]
    for k in LIST_FIELDS:
        parts.append(" ".join(p.get(k, [])))
    return " ".join(x for x in parts if x).strip()


def lines_to_list(text):
    return [x.strip() for x in str(text).replace(";", "\n").splitlines() if x.strip()]
