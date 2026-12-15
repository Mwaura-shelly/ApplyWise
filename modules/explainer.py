"""Plain-language match explanations and requirement-level evidence."""
import re
from .transferable import related_terms

LABELS = {"direct": "Evidenced in your skills", "mentioned": "Mentioned in your experience or projects",
          "transferable": "Possibly transferable (not direct evidence)", "not_found": "No evidence found in your profile"}


def _has(text, term):
    return bool(re.search(rf"(?<![\w+#]){re.escape(term)}(?![\w+#])", text.lower()))


def requirement_evidence(profile, required):
    """For each required skill, report what the profile actually shows."""
    skills = {str(s).lower().strip() for s in profile.get("skills", [])}
    sources = {k: " ".join(profile.get(k, [])) for k in ("experience", "projects", "certifications")}
    out = []
    for req in required:
        r = req.lower().strip()
        if r in skills or (len(r) > 3 and any(r in s for s in skills)):
            out.append({"requirement": req, "status": "direct", "detail": "Listed in your skills."})
            continue
        where = [name for name, txt in sources.items() if _has(txt, r)]
        if where:
            out.append({"requirement": req, "status": "mentioned",
                        "detail": "Found in your " + " and ".join(where) + "."})
            continue
        rel = [t for t in related_terms(r)
               if t in skills or any(_has(txt, t) for txt in sources.values())]
        if rel:
            out.append({"requirement": req, "status": "transferable",
                        "detail": "Related experience: " + ", ".join(rel[:3]) + ". This is not direct evidence."})
        else:
            out.append({"requirement": req, "status": "not_found", "detail": "Not found in your profile."})
    return out


def explain(profile, opp, matched, missing, field_hit, interests, semantic):
    out = []
    if matched:
        out.append("Skills on your profile that this role lists: " + ", ".join(matched) + ".")
    if field_hit:
        out.append(f"Your field of study ({profile.get('field_of_study')}) relates to this role's content.")
    if interests:
        out.append("Matches your stated interests: " + ", ".join(interests) + ".")
    if semantic >= 0.5:
        out.append("Your overall profile wording is close to the role description.")
    if missing:
        out.append("Listed skills not found in your skills list: " + ", ".join(missing) + ".")
    return out or ["Little overlap was found between your profile and this role."]