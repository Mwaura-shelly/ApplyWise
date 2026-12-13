"""CV text extraction and rule-based parsing. Never invents missing data."""
import io
import re

SKILLS = """python;java;javascript;sql;html;css;c++;c#;r;git;excel;power bi;tableau;data analysis;statistics;
machine learning;scikit-learn;pandas;numpy;react;django;flask;networking;cybersecurity;linux;
accounting;financial analysis;reporting;auditing;budgeting;taxation;quickbooks;
marketing;social media;content creation;seo;copywriting;market research;canva;branding;
adobe photoshop;adobe illustrator;video editing;graphic design;creativity;
autocad;solidworks;surveying;project management;mechanical maintenance;electrical wiring;safety;
patient care;first aid;nursing;record keeping;empathy;public health;
teaching;lesson planning;classroom management;mentoring;curriculum development;
recruitment;customer service;crm;microsoft office;organisation;confidentiality;negotiation;
supply chain;agribusiness;sales;communication;teamwork;leadership;problem solving;
attention to detail;interpersonal skills;time management;research;writing;presentation""".replace("\n", "").split(";")
SKILLS = [s.strip() for s in SKILLS if s.strip()]

SECTIONS = {
    "education": r"education|academic|qualifications",
    "experience": r"experience|employment|work history|attachment|internship",
    "projects": r"projects?",
    "certifications": r"certifications?|certificates|licen[sc]es|training",
    "skills": r"skills|competenc",
    "interests": r"career interests?|career objective|objective|interests",
}
LEVELS = [("PhD", r"ph\.?d|doctorate"), ("Master", r"master|msc|mba|\bma\b"),
          ("Bachelor", r"bachelor|bsc|\bba\b|\bbcom\b|b\.sc|undergraduate|degree"),
          ("Diploma", r"diploma"), ("Certificate", r"certificate")]


def extract_text(data: bytes, filename: str) -> str:
    """Return raw text from a PDF or DOCX. Raises ValueError for other formats."""
    name = filename.lower()
    if name.endswith(".pdf"):
        import fitz
        with fitz.open(stream=data, filetype="pdf") as doc:
            return "\n".join(page.get_text() for page in doc)
    if name.endswith(".docx"):
        import docx
        d = docx.Document(io.BytesIO(data))
        parts = [p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts.append(" ".join(c.text for c in row.cells))
        return "\n".join(parts)
    raise ValueError("Unsupported file type. Please upload a PDF or a .docx file.")


def _split_sections(lines):
    sections, current = {"_top": []}, "_top"
    for ln in lines:
        s = ln.strip().strip(":").lower()
        hit = None
        if 0 < len(s) <= 40:
            for key, pat in SECTIONS.items():
                if re.fullmatch(rf"(?:{pat})(?:\s*(?:&|and)\s*\w+)?", s):
                    hit = key
                    break
        if hit:
            current = hit
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(ln.strip())
    return sections


def _clean(items):
    out = []
    for i in items:
        i = re.sub(r"^[\-\u2022\*\u25aa\s]+", "", i).strip()
        if len(i) > 2:
            out.append(i)
    return out


def parse_cv(text: str) -> dict:
    """Turn raw CV text into structured profile fields; empty where not found."""
    lines = [l for l in (text or "").splitlines() if l.strip()]
    sec = _split_sections(lines)
    low = text.lower() if text else ""
    profile = {"name": "", "education_level": "", "field_of_study": "", "institution": "",
               "skills": [], "experience": [], "projects": [], "certifications": [],
               "interests": [], "email": "", "source": "cv"}

    for ln in lines[:6]:
        w = ln.split()
        if 2 <= len(w) <= 4 and all(re.fullmatch(r"[A-Za-z.'\-]+", x) for x in w) \
                and not re.search(r"curriculum|resume|vitae|cv", ln, re.I):
            profile["name"] = ln.strip().title()
            break
    m = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text or "")
    if m:
        profile["email"] = m.group(0)

    edu_text = "\n".join(sec.get("education", [])) or text or ""
    for level, pat in LEVELS:
        if re.search(pat, edu_text, re.I):
            profile["education_level"] = level
            break
    fm = re.search(r"(?:bachelor|master|diploma|certificate|bsc|msc|ba|ma|degree)[^\n,]{0,25}?\b(?:in|of)\s+"
                   r"([A-Z][A-Za-z&\s]{3,50}?)(?=\s*(?:,|\(|-|\u2013|at\b|from\b|\d|\n|$))", edu_text, re.I)
    if fm:
        field = re.sub(r"^(Science|Arts|Commerce|Engineering)\s+in\s+", "", fm.group(1).strip(), flags=re.I)
        profile["field_of_study"] = field.strip().title()
    inst_re = (r"((?:University|College|Institute|Polytechnic)\s+of\s+[A-Z][\w&]*(?:\s+[A-Z][\w&]*)*"
               r"|[A-Z][\w&]*(?:\s+[A-Z][\w&]*)*\s+(?:University|College|Institute|Polytechnic))")
    for ln in sec.get("education", []) or lines:
        im = re.search(inst_re, ln)
        if im:
            profile["institution"] = im.group(1).strip()
            break

    found = [s for s in SKILLS if re.search(rf"(?<![\w+#]){re.escape(s)}(?![\w+#])", low)]
    listed = []
    for ln in _clean(sec.get("skills", [])):
        listed += [x.strip() for x in re.split(r"[,;|]", ln) if 1 < len(x.strip()) < 40]
    seen, skills = set(), []
    for s in listed + found:
        if s.lower() not in seen:
            seen.add(s.lower())
            skills.append(s)
    profile["skills"] = skills

    for key in ("experience", "projects", "certifications"):
        profile[key] = _clean(sec.get(key, []))[:15]
    ints = []
    for ln in _clean(sec.get("interests", [])):
        ints += [x.strip() for x in re.split(r"[,;]", ln) if 2 < len(x.strip()) < 60]
    profile["interests"] = ints[:10]
    return profile
