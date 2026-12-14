# ApplyWise

AI-powered opportunity matching and career insights for students, recent graduates and entry-level job seekers.

ApplyWise reads your CV, builds a structured profile, and matches it to live job and internship listings. Every recommendation comes with a plain-language explanation of why it was suggested.

## Features

- **CV analysis:** upload a PDF or Word (.docx) CV. ApplyWise extracts your name, education level, field of study, institution, skills, experience, projects, certifications and career interests.
- **No invented data:** anything missing from the CV is flagged as "not found" instead of being guessed.
- **Manual profile option:** users without a CV can build a profile by hand.
- **Editable profile:** review, correct and complete the extracted details once, then reuse them across the app.
- **Live opportunities:** listings are fetched from public job boards and link to the original posting.
- **Filters:** industry, location, opportunity type, experience level, application status and closing date.
- **Hybrid matching:** keyword matching, semantic similarity and profile-to-listing comparison are combined into a score out of 100.
- **Explainable results:** each match shows the skills, interests and qualifications that contributed to it, what your profile confirms, and what is not verified.
- **Light and dark appearance:** choose Auto, Light or Dark from the sidebar.

## How it works

```
Dashboard -> Analyse My CV -> Review My Profile -> Find Opportunities
```

Alternative path: **Dashboard -> Build Profile Manually -> Review My Profile -> Find Opportunities**

## Technologies

Python, Streamlit, Pandas, NumPy, PyMuPDF, python-docx, scikit-learn and Sentence Transformers.

## Project structure

```
applywise/
├── app.py                      # Streamlit interface and navigation
├── requirements.txt
├── README.md
├── modules/
│   ├── cv_parser.py            # PDF/DOCX text extraction and CV parsing
│   ├── profile.py              # Profile defaults, completeness, helpers
│   ├── keyword_matcher.py      # Keyword matching
│   ├── semantic_matcher.py     # Semantic similarity (with TF-IDF fallback)
│   ├── recommender.py          # Combined scoring and ranking
│   ├── eligibility.py          # Confirmed vs unverified requirements
│   ├── explainer.py            # Match explanations
│   ├── filters.py              # Opportunity filtering
│   └── live_sources.py         # Live job listing sources
└── data/
    └── opportunities.csv       # Optional sample data (not used by the live view)
```

## Installation

You need Python 3.9 or newer.

```bash
# 1. Go to the project folder
cd applywise

# 2. (Recommended) create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Mac / Linux

# 3. Install the dependencies
python -m pip install -r requirements.txt
```

`sentence-transformers` is a large package and downloads a language model (`all-MiniLM-L6-v2`) the first time it runs. If you want a lighter install, remove it from `requirements.txt`. ApplyWise then falls back to TF-IDF similarity automatically.

## Running the app

```bash
python -m streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

## Using ApplyWise

1. Open **Analyse My CV** and upload a PDF or .docx file, or choose to build your profile manually.
2. On **Review My Profile**, check the extracted details, fix anything wrong, add career interests and click **Save profile**.
3. On **Find Opportunities**, search by keyword, apply filters and open any result to see the match explanation.
4. Use **View listing and apply** to go to the original posting.

## How scoring works

The match score out of 100 combines three signals:

| Signal | Weight | What it measures |
| --- | --- | --- |
| Keyword match | 45% | Overlap between your skills and the skills found in the listing |
| Semantic similarity | 35% | How close your overall profile is to the listing text |
| Profile fit | 20% | Field of study, career interests and education level |

If a listing has no detectable skills, the other two signals are rebalanced to fill the score.

## Data sources

Live listings come from free public APIs:

- **Remotive** (remote jobs). Listings are delayed by about 24 hours, and the source must be credited, which the app does.
- **Arbeitnow** (mostly European and remote jobs).

Results are cached for one hour to respect rate limits. An internet connection is required.

## Limitations

- Match scores show how well a profile fits a listing. **They are not a probability of being hired.**
- ApplyWise does not read education or experience requirements from live listings. They are shown as **not verified**.
- Listings do not include closing dates, so they are shown as Open without confirmation. Always check the original posting.
- The current sources cover mostly remote and European jobs. Many roles restrict applicants by country, so check the location before applying.
- CV parsing is rule-based, so it works best with CVs that have clear section headings. Scanned (image-only) PDFs are not supported.
- Match results depend on how much detail your profile contains.

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `streamlit` is underlined in VS Code | Select the right interpreter with Ctrl+Shift+P, then **Python: Select Interpreter**, and pick your `venv` |
| `streamlit` command not found | Use `python -m streamlit run app.py` |
| "Could not be reached" warning on live listings | Check your internet connection, then try again later |
| No readable text found in a CV | Use a text-based PDF or .docx file, or build the profile manually |
| Syntax error after editing `app.py` | Run `python -m py_compile app.py` to find the exact line |

## Future improvements

- Add sources with local coverage, such as an API with a free key that supports Kenyan listings.
- Parse education and experience requirements from listings.
- Add saved opportunities and application tracking.