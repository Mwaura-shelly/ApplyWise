"""ApplyWise - Streamlit entry point. Run: python -m streamlit run app.py"""
from html import escape as esc
import streamlit as st
from modules import cv_parser, profile as pf, filters, recommender, live_sources

st.set_page_config(page_title="ApplyWise", page_icon="🌿", layout="wide")
PAGES = ["Dashboard", "Analyse My CV", "Review My Profile", "Find Opportunities", "About ApplyWise"]

LIGHT = ("color-scheme:light;--bg:#FAF7F0;--surface:#FFFFFF;--text:#1D2B24;--mute:#566860;"
         "--heading:#1F4D3A;--btn:#1F4D3A;--btn-hover:#163A2B;--sidebar:#DCE6D8;--border:#C5D3C1;"
         "--input-bg:#FFFFFF;--pill-bg:#DCE6D8;--pill-text:#1F4D3A;--lav-bg:#E6E1F2;--lav-text:#3D3560;"
         "--open:#2E7D5B;--closed:#9B4A4A;--shadow:rgba(31,77,58,.08);"
         "--accent:#3F8F6B;--accent2:#8B7FC7;--highlight:#C9962B;")
DARK = ("color-scheme:dark;--bg:#121A16;--surface:#1B2621;--text:#E8EFEA;--mute:#A3B4AA;"
        "--heading:#A9CDB5;--btn:#2F7A5A;--btn-hover:#3A8F6A;--sidebar:#17211C;--border:#33433B;"
        "--input-bg:#1B2621;--pill-bg:#2A3B32;--pill-text:#CFE3D6;--lav-bg:#302B45;--lav-text:#D9D3EE;"
        "--open:#5FC08F;--closed:#E08A8A;--shadow:rgba(0,0,0,.35);"
        "--accent:#3F8F6B;--accent2:#8B7FC7;--highlight:#C9962B;")

BASE_CSS = """
.stApp{background:var(--bg);color:var(--text);font-family:'Segoe UI','Helvetica Neue',Arial,sans-serif}
[data-testid="stHeader"]{background:var(--bg)}
h1,h2,h3{font-family:Georgia,'Times New Roman',serif!important;color:var(--heading)!important;letter-spacing:-.01em}
.stApp p,.stApp li,.stApp label,[data-testid="stWidgetLabel"] p,
[data-testid="stCaptionContainer"],[data-testid="stMarkdownContainer"]{color:var(--text)}

section[data-testid="stSidebar"]{background:var(--sidebar);border-right:1px solid var(--border)}
section[data-testid="stSidebar"] h2{font-size:1.8rem}
section[data-testid="stSidebar"] label,section[data-testid="stSidebar"] p{color:var(--text);font-weight:500}

.card{background:var(--surface);border-radius:14px;padding:1.2rem 1.4rem;box-shadow:0 2px 10px var(--shadow);
      margin-bottom:1rem;border:1px solid var(--border);border-left:4px solid var(--accent);color:var(--text)}
.card:has(.score){border-left:4px solid var(--highlight)}
.hero{background:#1F4D3A;border-radius:18px;padding:2rem 2.2rem;margin-bottom:1.2rem}
.hero h1{color:#fff!important;margin:0 0 .4rem 0}
.hero p{color:#E4EEE7!important;max-width:640px;margin:0}

.pill{display:inline-block;background:var(--pill-bg);color:var(--pill-text)!important;border-radius:999px;
      padding:.15rem .7rem;margin:.1rem;font-size:.82rem}
.pill.lav{background:var(--lav-bg);color:var(--lav-text)!important}
.score{font-family:Georgia,'Times New Roman',serif;font-size:2rem;color:var(--heading)!important;line-height:1}
.mute{color:var(--mute)!important;font-size:.9rem}
.st-open{color:var(--open)!important;font-weight:700}
.st-closed{color:var(--closed)!important;font-weight:700}

.stButton>button,.stFormSubmitButton>button,.stDownloadButton>button,.stLinkButton a{
  background:var(--btn);border:0;border-radius:10px;padding:.55rem 1.2rem;font-weight:500}
.stButton>button *,.stFormSubmitButton>button *,.stDownloadButton>button *,.stLinkButton a,.stLinkButton a *{
  color:#fff!important}
.stButton>button:hover,.stFormSubmitButton>button:hover,.stLinkButton a:hover{background:var(--btn-hover)}

.stApp input,.stApp textarea,.stApp [data-baseweb="select"]>div,.stApp [data-baseweb="input"]>div{
  background:var(--input-bg)!important;color:var(--text)!important;border:1px solid var(--border)!important}
.stApp textarea::placeholder,.stApp input::placeholder{color:var(--mute)!important}
[data-baseweb="popover"] li,[data-baseweb="popover"] div{color:var(--text)!important;background:var(--surface)}
span[data-baseweb="tag"]{background:var(--pill-bg)!important}
span[data-baseweb="tag"] *{color:var(--pill-text)!important}

[data-testid="stExpander"] details{background:var(--surface);border:1px solid var(--border);border-radius:12px}
[data-testid="stExpander"] summary p{color:var(--text)!important}
[data-testid="stFileUploaderDropzone"]{background:var(--surface);border:1px dashed var(--border)}
[data-testid="stFileUploaderDropzone"] *{color:var(--text)!important}
[data-testid="stAlert"] p{color:var(--text)!important}
[data-testid="stProgress"] [role="progressbar"]>div>div{background:var(--accent)}
hr{border-color:var(--border)}

.stApp a{color:var(--accent)!important}
.stApp :focus-visible{outline:2px solid var(--accent2)!important;outline-offset:2px}
::selection{background:var(--accent2);color:#fff}
"""


def build_css(mode):
    if mode == "Light":
        root = ":root{" + LIGHT + "}"
    elif mode == "Dark":
        root = ":root{" + DARK + "}"
    else:  # Auto: follow the device setting
        root = ":root{" + LIGHT + "}@media (prefers-color-scheme: dark){:root{" + DARK + "}}"
    return "<style>" + root + BASE_CSS + "</style>"


def pills(items, cls=""):
    if not items:
        return '<span class="mute">None found</span>'
    return "".join(f'<span class="pill {cls}">{esc(str(i))}</span>' for i in items)


def go(page_name):
    st.session_state["nav"] = page_name


def set_profile(p):
    st.session_state["profile"] = p
    st.session_state["ver"] += 1
    st.session_state["saved"] = False


@st.cache_data(ttl=3600, show_spinner="Fetching live listings...")
def get_live(query):
    return live_sources.load_live(query)


for k, v in {"nav": "Dashboard", "profile": None, "ver": 0, "saved": False, "viewed": False}.items():
    st.session_state.setdefault(k, v)

st.sidebar.markdown("## ApplyWise")
st.sidebar.radio("Navigate", PAGES, key="nav")
st.sidebar.selectbox("Appearance", ["Auto", "Light", "Dark"], key="theme_mode")
st.markdown(build_css(st.session_state["theme_mode"]), unsafe_allow_html=True)

page = st.session_state["nav"]
profile = st.session_state["profile"]

# ---------------------------------------------------------------- Dashboard
if page == "Dashboard":
    st.markdown('<div class="hero"><h1>Find opportunities that fit your background</h1>'
                '<p>Upload your CV and ApplyWise builds your profile, then matches it to internships, '
                'attachments, graduate programmes and entry-level jobs across industries.</p></div>',
                unsafe_allow_html=True)
    c1, c2, _ = st.columns([1, 1, 2])
    c1.button("Analyse my CV", on_click=go, args=("Analyse My CV",), key="d_cv")
    c2.button("Build profile manually", on_click=go, args=("Review My Profile",), key="d_manual")

    steps = [("Profile created", bool(profile)),
             ("Profile saved", st.session_state["saved"]),
             ("Opportunities viewed", st.session_state["viewed"])]
    st.progress(sum(done for _, done in steps) / 3)
    st.caption("  |  ".join(("Done: " if done else "To do: ") + n for n, done in steps))

    a, b = st.columns(2)
    with a:
        st.markdown("### Your profile")
        if profile:
            st.markdown(
                f'<div class="card"><b>{esc(profile.get("name") or "Name not set")}</b><br>'
                f'<span class="mute">{esc(profile.get("education_level") or "Level not set")} in '
                f'{esc(profile.get("field_of_study") or "field not set")}</span><br>'
                f'{pills(profile["skills"][:8])}<br>'
                f'<span class="mute">Profile {pf.completeness(profile)}% complete</span></div>',
                unsafe_allow_html=True)
        else:
            st.info("No profile yet. Analyse a CV or build one manually to begin.")
    with b:
        st.markdown("### Opportunities")
        st.markdown('<div class="card">Live listings from public job boards, matched to your profile. '
                    'Open <b>Find Opportunities</b> to search.</div>', unsafe_allow_html=True)

    st.markdown("### How it works")
    st.markdown("1. **Analyse** your CV (PDF or Word).\n"
                "2. **Review** the extracted profile and fix anything wrong.\n"
                "3. **Find** opportunities ranked with an explanation for each match.")

# ---------------------------------------------------------------- CV analysis
elif page == "Analyse My CV":
    st.title("Analyse my CV")
    st.write("Upload a PDF or Word (.docx) CV. We extract profile fields; you can correct them next.")
    up = st.file_uploader(
    "Choose a CV from your device",
    type=["pdf", "docx"],
    key="cv_up",
    help="Browse your computer and select your CV."
)
    if up is not None:
        if not up.name.lower().endswith((".pdf", ".docx")):
            st.error("Unsupported file format. Please upload a PDF or .docx file.")
        else:
            try:
                text = cv_parser.extract_text(up.getvalue(), up.name)
                if len(text.strip()) < 50:
                    st.error("No readable text found. Scanned CVs are not supported; "
                             "try a text-based file or build your profile manually.")
                else:
                    p = cv_parser.parse_cv(text)
                    st.success("CV analysed.")
                    miss = pf.missing_fields(p)
                    found = [label for label in pf.LABELS.values() if label not in miss]
                    st.markdown(
                        f'<div class="card"><b>Found:</b> {pills(found)}<br>'
                        f'<b>Not found:</b> {pills(miss, "lav")}</div>',
                        unsafe_allow_html=True)
                    st.button("Review my profile", key="cv_review",
                              on_click=lambda: (set_profile(p), go("Review My Profile")))
            except Exception as e:
                st.error(f"The file could not be processed ({type(e).__name__}). "
                         "Check that it is not corrupted or password-protected.")
    st.divider()
    st.button("I do not have a CV - build my profile manually", key="cv_manual",
              on_click=lambda: (set_profile(pf.empty_profile()), go("Review My Profile")))

# ---------------------------------------------------------------- Review profile
elif page == "Review My Profile":
    st.title("Review my profile")
    if profile is None:
        profile = pf.empty_profile()
        set_profile(profile)
    v = st.session_state["ver"]
    miss = pf.missing_fields(profile)
    if miss:
        st.info("Not found or empty: " + ", ".join(miss) + ". Complete what you can; nothing is invented.")
    with st.form("profile_form"):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name", profile["name"], key=f"n{v}")
        inst = c2.text_input("Institution", profile["institution"], key=f"i{v}")
        lvl = profile["education_level"] if profile["education_level"] in pf.EDU_LEVELS else ""
        level = c1.selectbox("Education level", pf.EDU_LEVELS, pf.EDU_LEVELS.index(lvl), key=f"l{v}")
        field = c2.text_input("Field of study", profile["field_of_study"], key=f"f{v}")
        area = {}
        for key, label in (("skills", "Skills (one per line)"),
                           ("interests", "Career interests (one per line)"),
                           ("experience", "Work experience"),
                           ("projects", "Projects"),
                           ("certifications", "Certifications")):
            area[key] = st.text_area(label, "\n".join(profile[key]), height=110, key=f"{key}{v}")
        if st.form_submit_button("Save profile"):
            new = dict(profile, name=name.strip(), institution=inst.strip(),
                       education_level=level, field_of_study=field.strip(),
                       **{k: pf.lines_to_list(t) for k, t in area.items()})
            if not pf.is_usable(new):
                st.error("Add at least one skill, interest or field of study so we can find matches.")
            else:
                st.session_state["profile"] = new
                st.session_state["saved"] = True
                st.success("Profile saved.")
    if st.session_state["saved"]:
        st.button("Find opportunities", key="rp_find", on_click=go, args=("Find Opportunities",))

# ---------------------------------------------------------------- Opportunities
elif page == "Find Opportunities":
    st.title("Find opportunities")
    if not pf.is_usable(profile):
        st.warning("Complete and save your profile first.")
        st.button("Go to profile", key="fo_prof", on_click=go, args=("Review My Profile",))
    else:
        default_q = ((profile.get("interests") or [""])[0] or profile.get("field_of_study")
                     or (profile.get("skills") or [""])[0])
        query = st.text_input("Search keyword", default_q, key=f"f_query{st.session_state['ver']}")
        opps, warns = get_live(query.strip())
        for w in warns:
            st.warning(w + " Check your internet connection.")
        st.caption("Live listings come from Remotive and Arbeitnow (mostly remote and European jobs). "
                   "Education and experience requirements are not parsed, so read each posting. "
                   "Match scores compare your profile with a listing; they are not a chance of being hired.")

        if opps.empty:
            st.info("No listings found. Try a different keyword.")
        else:
            st.session_state["viewed"] = True
            with st.expander("Filters", expanded=True):
                c = st.columns(3)
                ind = c[0].multiselect("Industry", sorted(opps["industry"].unique()), key="f_ind")
                loc = c[1].multiselect("Location", sorted(opps["location"].unique()), key="f_loc")
                typ = c[2].multiselect("Opportunity type", sorted(opps["type"].unique()), key="f_typ")
            subset = filters.apply_filters(opps, ind, loc, typ)
            ranked, method = recommender.recommend(profile, subset)
            if ranked.empty:
                st.info("No opportunities match these filters. Try removing one.")
            else:
                st.caption(f"{len(ranked)} results. Semantic method: {method}.")
                for _, r in ranked.iterrows():
                    l, rt = st.columns([5, 1])
                    posted = f" | Posted {esc(str(r['posted']))}" if r.get("posted") else ""
                    l.markdown(
                        f'<div class="card"><b style="font-size:1.1rem">{esc(str(r["title"]))}</b><br>'
                        f'<span class="mute">{esc(str(r["organisation"]))} | {esc(str(r["industry"]))} | '
                        f'{esc(str(r["location"]))} | {esc(str(r["type"]))}{posted}</span></div>',
                        unsafe_allow_html=True)
                    rt.markdown(
                        f'<div class="card"><span class="score">{r["score"]}</span><br>'
                        f'<span class="mute">match score /100</span></div>',
                        unsafe_allow_html=True)
                    with st.expander("Details and match explanation"):
                        st.write(r["description"])
                        skills = ", ".join(x for x in str(r["required_skills"]).split(";") if x) or "None detected"
                        st.markdown(f"**Skills detected in the listing:** {skills}")
                        st.markdown("**Why it was recommended**")
                        for w in r["why"]:
                            st.markdown(f"- {w}")
                        st.markdown("**Confirmed from your profile**")
                        for w in r["elig"]["confirmed"] or ["Nothing confirmed yet"]:
                            st.markdown(f"- {w}")
                        st.markdown("**Not verified**")
                        for w in r["elig"]["unverified"]:
                            st.markdown(f"- {w}")
                        if r["application_link"]:
                            st.link_button("View listing and apply", r["application_link"])
                            if r.get("source"):
                                st.caption(f"Source: {r['source']}")
                        else:
                            st.caption("No application link was provided for this listing.")

# ---------------------------------------------------------------- About
elif page == "About ApplyWise":
    st.title("About ApplyWise")
    st.write("ApplyWise helps students, recent graduates and entry-level job seekers find internships, "
             "industrial attachments, graduate programmes, apprenticeships, traineeships and entry-level jobs "
             "that fit their background, whatever they studied.")

    st.markdown("### What ApplyWise does")
    st.markdown("- Reads your CV and builds your profile for you, so you don't retype what you've already written.\n"
                "- Lets you correct or complete anything it missed.\n"
                "- Matches your profile to opportunities across many industries.\n"
                "- Explains every recommendation so you can see why a role was suggested.")

    st.markdown("### Main features")
    st.markdown("- **CV analysis:** upload a PDF or Word CV, or build your profile manually.\n"
                "- **Editable profile:** review, correct and save your details once, then reuse them everywhere.\n"
                "- **Opportunity search:** search live listings and filter by industry, location and type.\n"
                "- **Match scores:** see how closely each role fits your skills, studies and interests.\n"
                "- **Clear reasons:** each match shows what is confirmed by your profile and what has not been verified.")

    st.markdown("### Good to know")
    st.markdown("Match scores show how well your profile fits a listing. They are not a chance of being hired. "
                "Listings come from public job boards, so always read the full posting and check the location "
                "and requirements before you apply.")