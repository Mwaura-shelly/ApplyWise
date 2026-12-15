"""Skill groups used to flag potentially transferable experience (never treated as direct evidence)."""
GROUPS = [
    {"data analysis", "excel", "statistics", "sql", "power bi", "tableau", "research", "reporting", "pandas"},
    {"python", "java", "javascript", "c++", "c#", "r", "sql", "html", "css", "git"},
    {"accounting", "financial analysis", "auditing", "budgeting", "taxation", "quickbooks", "reporting", "excel"},
    {"marketing", "social media", "content creation", "seo", "copywriting", "market research", "canva",
     "branding", "sales"},
    {"graphic design", "adobe photoshop", "adobe illustrator", "canva", "creativity", "video editing"},
    {"communication", "presentation", "writing", "customer service", "teaching", "negotiation",
     "interpersonal skills", "sales"},
    {"teamwork", "leadership", "mentoring", "project management", "time management", "organisation"},
    {"teaching", "lesson planning", "classroom management", "mentoring", "curriculum development"},
    {"patient care", "first aid", "nursing", "empathy", "public health", "record keeping"},
    {"recruitment", "customer service", "interpersonal skills", "confidentiality", "communication"},
    {"problem solving", "research", "data analysis", "project management", "attention to detail"},
    {"autocad", "solidworks", "surveying", "mechanical maintenance", "electrical wiring", "safety"},
    {"supply chain", "agribusiness", "sales", "negotiation", "project management"},
    {"microsoft office", "excel", "organisation", "record keeping"},
]


def related_terms(term):
    term = term.lower().strip()
    out = set()
    for g in GROUPS:
        if term in g:
            out |= g
    out.discard(term)
    return sorted(out)