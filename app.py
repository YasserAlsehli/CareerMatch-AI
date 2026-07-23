import re
from collections import Counter
from io import BytesIO

import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


st.set_page_config(
    page_title="CareerMatch AI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .stApp {background: #f8fafc;}
        .hero {
            padding: 1.7rem 1.8rem;
            border-radius: 20px;
            background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
            color: white;
            margin-bottom: 1.4rem;
        }
        .hero h1 {margin: 0; font-size: 2.25rem;}
        .hero p {margin: .55rem 0 0 0; color: #dbeafe;}
        .card {
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 1.1rem 1.2rem;
            min-height: 120px;
        }
        .pill {
            display: inline-block;
            padding: .3rem .65rem;
            margin: .2rem .18rem .2rem 0;
            border-radius: 999px;
            background: #e0e7ff;
            color: #3730a3;
            font-size: .86rem;
            font-weight: 600;
        }
        .pill-missing {
            background: #fee2e2;
            color: #991b1b;
        }
        .small-note {color: #64748b; font-size: .88rem;}
        div[data-testid="stMetric"] {
            background: white;
            border: 1px solid #e2e8f0;
            padding: 1rem;
            border-radius: 16px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


SKILLS = {
    "Data & BI": [
        "excel", "power bi", "tableau", "sql", "mysql", "postgresql", "python",
        "pandas", "numpy", "matplotlib", "seaborn", "data analysis", "data analytics",
        "dashboard", "data visualization", "power query", "dax", "statistics",
        "machine learning", "scikit-learn", "etl", "data cleaning", "reporting",
    ],
    "Business": [
        "project management", "stakeholder management", "business analysis",
        "communication", "leadership", "problem solving", "teamwork", "presentation",
        "strategic planning", "requirements gathering", "kpi", "process improvement",
    ],
    "Cloud & Technology": [
        "aws", "azure", "google cloud", "git", "github", "streamlit", "api",
        "database", "cloud", "automation", "artificial intelligence", "ai",
    ],
}

SECTION_PATTERNS = {
    "Contact details": [r"email", r"phone", r"linkedin", r"github"],
    "Professional summary": [r"summary", r"profile", r"objective"],
    "Experience": [r"experience", r"employment", r"work history"],
    "Education": [r"education", r"academic"],
    "Skills": [r"skills", r"technical skills", r"competencies"],
    "Projects": [r"projects", r"portfolio"],
}

ACTION_VERBS = {
    "achieved", "analyzed", "automated", "built", "created", "designed", "developed",
    "improved", "increased", "led", "managed", "optimized", "reduced", "implemented",
    "delivered", "generated", "coordinated", "evaluated", "presented", "supported",
}


@st.cache_data(show_spinner=False)
def extract_pdf_text(file_bytes: bytes) -> tuple[str, int]:
    reader = PdfReader(BytesIO(file_bytes))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    return text.strip(), len(reader.pages)


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def similarity_score(cv_text: str, job_text: str) -> float:
    try:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        matrix = vectorizer.fit_transform([cv_text, job_text])
        return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)
    except ValueError:
        return 0.0


def find_skills(text: str) -> dict[str, list[str]]:
    lowered = normalize(text)
    found: dict[str, list[str]] = {}
    for category, skills in SKILLS.items():
        matches = []
        for skill in skills:
            if re.search(rf"(?<!\w){re.escape(skill)}(?!\w)", lowered):
                matches.append(skill)
        found[category] = sorted(set(matches))
    return found


def flatten_skills(skills_by_category: dict[str, list[str]]) -> set[str]:
    return {skill for values in skills_by_category.values() for skill in values}


def extract_job_keywords(job_text: str, limit: int = 18) -> list[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z+#.-]{2,}", job_text.lower())
    excluded = set(ENGLISH_STOP_WORDS) | {
        "job", "role", "work", "team", "company", "candidate", "required", "preferred",
        "responsibilities", "requirements", "including", "using", "years", "skills",
        "ability", "strong", "excellent", "position", "knowledge", "experience",
    }
    counts = Counter(word.strip(".-") for word in words if word.strip(".-") not in excluded)
    return [word for word, _ in counts.most_common(limit)]


def detect_sections(cv_text: str) -> dict[str, bool]:
    lowered = normalize(cv_text)
    return {
        section: any(re.search(rf"\b{pattern}\b", lowered) for pattern in patterns)
        for section, patterns in SECTION_PATTERNS.items()
    }


def calculate_ats_score(
    cv_text: str,
    pages: int,
    match_score: float,
    required_skills: set[str],
    cv_skills: set[str],
    sections: dict[str, bool],
) -> tuple[int, dict[str, float]]:
    skill_coverage = 100.0 if not required_skills else len(required_skills & cv_skills) / len(required_skills) * 100
    section_score = sum(sections.values()) / len(sections) * 100
    quantified = len(re.findall(r"(?:\b\d+(?:\.\d+)?%|\b\d+[+]?)", cv_text))
    impact_score = min(100.0, quantified * 12.5)
    verb_count = sum(1 for verb in ACTION_VERBS if re.search(rf"\b{verb}\b", cv_text.lower()))
    action_score = min(100.0, verb_count * 10)
    length_score = 100.0 if 1 <= pages <= 2 else (75.0 if pages == 3 else 50.0)

    components = {
        "Content match": match_score,
        "Skill coverage": skill_coverage,
        "CV sections": section_score,
        "Measured achievements": impact_score,
        "Action verbs": action_score,
        "CV length": length_score,
    }
    ats = (
        match_score * 0.30
        + skill_coverage * 0.25
        + section_score * 0.15
        + impact_score * 0.12
        + action_score * 0.10
        + length_score * 0.08
    )
    return round(min(100, ats)), components


def score_label(score: float) -> str:
    if score >= 80:
        return "Excellent fit"
    if score >= 65:
        return "Good fit"
    if score >= 45:
        return "Moderate fit"
    return "Needs improvement"


def make_recommendations(
    missing_skills: list[str],
    missing_sections: list[str],
    components: dict[str, float],
    pages: int,
) -> list[str]:
    recommendations: list[str] = []
    if missing_skills:
        recommendations.append(
            "Add relevant missing skills only when they truthfully reflect your experience: "
            + ", ".join(missing_skills[:8])
            + "."
        )
    if missing_sections:
        recommendations.append("Add or clearly label these CV sections: " + ", ".join(missing_sections) + ".")
    if components["Measured achievements"] < 60:
        recommendations.append("Rewrite achievements with numbers, percentages, time saved, revenue, volume, or accuracy improvements.")
    if components["Action verbs"] < 60:
        recommendations.append("Start bullet points with strong action verbs such as analyzed, built, improved, automated, led, or delivered.")
    if pages > 2:
        recommendations.append("Reduce the CV to one or two focused pages unless your seniority requires more detail.")
    if components["Content match"] < 55:
        recommendations.append("Tailor the professional summary and most relevant experience bullets to the target role.")
    if not recommendations:
        recommendations.append("The CV is well aligned. Proofread it and verify that every claim is accurate before applying.")
    return recommendations


def render_pills(items: list[str], missing: bool = False) -> None:
    if not items:
        st.caption("None detected")
        return
    css_class = "pill pill-missing" if missing else "pill"
    html = "".join(f'<span class="{css_class}">{item}</span>' for item in items)
    st.markdown(html, unsafe_allow_html=True)


def build_report(
    match: float,
    ats: int,
    pages: int,
    matched_skills: list[str],
    missing_skills: list[str],
    recommendations: list[str],
    job_keywords: list[str],
) -> str:
    lines = [
        "CAREERMATCH AI - CV ANALYSIS REPORT",
        "=" * 42,
        f"Overall Match Score: {match:.1f}%",
        f"ATS Readiness Score: {ats}%",
        f"CV Pages: {pages}",
        f"Assessment: {score_label(match)}",
        "",
        "MATCHED SKILLS",
        ", ".join(matched_skills) if matched_skills else "No predefined skills detected.",
        "",
        "MISSING OR UNDER-REPRESENTED SKILLS",
        ", ".join(missing_skills) if missing_skills else "No missing predefined skills detected.",
        "",
        "IMPORTANT JOB KEYWORDS",
        ", ".join(job_keywords) if job_keywords else "No keywords detected.",
        "",
        "RECOMMENDATIONS",
    ]
    lines.extend(f"{i}. {rec}" for i, rec in enumerate(recommendations, start=1))
    lines.extend([
        "",
        "Note: This report is an automated screening aid, not an official ATS result or hiring decision.",
    ])
    return "\n".join(lines)


st.markdown(
    """
    <div class="hero">
        <h1>🎯 CareerMatch AI</h1>
        <p>Compare your CV with a job description, identify skill gaps, and improve ATS readiness.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("How it works")
    st.write("1. Upload a text-based PDF CV.")
    st.write("2. Paste the complete job description.")
    st.write("3. Review the match, skill gaps, and recommendations.")
    st.divider()
    st.info("The score is an estimate based on text similarity and CV-quality signals. It is not an official employer ATS score.")

left, right = st.columns([1, 1], gap="large")
with left:
    cv_file = st.file_uploader("Upload your CV", type=["pdf"], help="Use a text-based PDF, not a scanned image.")
with right:
    job_description = st.text_area(
        "Paste the job description",
        height=190,
        placeholder="Paste responsibilities, requirements, and preferred qualifications here...",
    )

analyze = st.button("Analyze CV", type="primary", use_container_width=True)

if analyze:
    if not cv_file or not job_description.strip():
        st.warning("Upload a PDF CV and paste a job description before running the analysis.")
        st.stop()

    try:
        with st.spinner("Analyzing your CV..."):
            cv_text, page_count = extract_pdf_text(cv_file.getvalue())
    except Exception as exc:
        st.error(f"The PDF could not be read: {exc}")
        st.stop()

    if len(cv_text) < 80:
        st.error("Very little text was extracted. Upload a text-based PDF instead of a scanned image.")
        st.stop()

    match = similarity_score(cv_text, job_description)
    cv_skills_by_category = find_skills(cv_text)
    job_skills_by_category = find_skills(job_description)
    cv_skills = flatten_skills(cv_skills_by_category)
    required_skills = flatten_skills(job_skills_by_category)
    matched_skills = sorted(cv_skills & required_skills)
    missing_skills = sorted(required_skills - cv_skills)
    sections = detect_sections(cv_text)
    ats, components = calculate_ats_score(
        cv_text, page_count, match, required_skills, cv_skills, sections
    )
    keywords = extract_job_keywords(job_description)
    missing_keywords = [word for word in keywords if word not in normalize(cv_text)]
    missing_sections = [section for section, present in sections.items() if not present]
    recommendations = make_recommendations(missing_skills, missing_sections, components, page_count)

    st.divider()
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall Match", f"{match:.0f}%")
    m2.metric("ATS Readiness", f"{ats}%")
    m3.metric("Required Skills Found", f"{len(matched_skills)}/{len(required_skills)}")
    m4.metric("CV Pages", page_count)

    st.subheader(score_label(match))
    st.progress(min(1.0, match / 100))

    tab1, tab2, tab3, tab4 = st.tabs([
        "Overview", "Skills & Keywords", "ATS Check", "Interview Prep"
    ])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("### Top recommendations")
            for rec in recommendations:
                st.write(f"• {rec}")
            st.markdown('</div>', unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="card">', unsafe_allow_html=True)
            st.markdown("### Analysis summary")
            st.write(f"Your CV has a **{match:.1f}%** textual match with this role.")
            st.write(f"The estimated ATS-readiness score is **{ats}%**.")
            st.write(f"Detected **{len(cv_skills)}** CV skills and **{len(required_skills)}** job-related skills from the built-in skill library.")
            st.markdown('<p class="small-note">Scores are directional and should be reviewed with human judgment.</p>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("### Matched skills")
            render_pills(matched_skills)
        with c2:
            st.markdown("### Missing or under-represented skills")
            render_pills(missing_skills, missing=True)

        st.markdown("### Important job keywords")
        render_pills(keywords)
        st.markdown("### Keywords not clearly found in the CV")
        render_pills(missing_keywords, missing=True)

        with st.expander("View detected skills by category"):
            for category in SKILLS:
                st.markdown(f"**{category} — CV**")
                render_pills(cv_skills_by_category[category])
                st.markdown(f"**{category} — Job description**")
                render_pills(job_skills_by_category[category])

    with tab3:
        st.markdown("### ATS component scores")
        for name, value in components.items():
            st.write(f"**{name}: {value:.0f}%**")
            st.progress(min(1.0, value / 100))

        st.markdown("### CV section check")
        for section, present in sections.items():
            st.write(("✅" if present else "⚠️") + f" {section}")

    with tab4:
        role_skills = matched_skills[:4] or sorted(required_skills)[:4]
        questions = [
            "Tell me about yourself and explain why your background fits this role.",
            "Why are you interested in this position and this organization?",
            "Describe a project where you used data to solve a business problem.",
            "How do you validate data quality before presenting results?",
            "Tell me about a time you handled competing stakeholder expectations.",
        ]
        questions.extend(
            f"Describe a practical example where you used {skill}."
            for skill in role_skills
        )
        for index, question in enumerate(questions, start=1):
            st.write(f"**{index}.** {question}")

    report = build_report(
        match,
        ats,
        page_count,
        matched_skills,
        missing_skills,
        recommendations,
        keywords,
    )
    st.download_button(
        "Download analysis report",
        data=report,
        file_name="careermatch_analysis.txt",
        mime="text/plain",
        use_container_width=True,
    )
