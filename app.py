
import re
from collections import Counter

import pandas as pd
import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


st.set_page_config(
    page_title="CareerMatch AI",
    page_icon="🎯",
    layout="wide",
)

st.markdown(
    """
    <style>
    .main-title {
        font-size: 2.4rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        color: #666;
        margin-bottom: 1.5rem;
    }
    .result-card {
        padding: 1rem;
        border-radius: 14px;
        border: 1px solid #e6e6e6;
        background: #fafafa;
        margin-bottom: 0.75rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SKILLS = [
    "excel", "power bi", "tableau", "sql", "python", "pandas", "numpy",
    "matplotlib", "data analysis", "data visualization", "machine learning",
    "statistics", "dashboard", "reporting", "power query", "vlookup",
    "pivot table", "communication", "teamwork", "problem solving",
    "project management", "english", "arabic", "streamlit", "git", "github",
    "microsoft office", "word", "powerpoint", "customer service",
    "administration", "data cleaning", "business intelligence"
]

STOP_WORDS = {
    "and", "the", "with", "for", "from", "this", "that", "you", "your",
    "are", "will", "our", "have", "has", "job", "role", "work", "using",
    "into", "about", "who", "their", "they", "skills", "required",
    "experience", "years", "responsibilities", "requirements"
}


def extract_pdf_text(uploaded_file) -> str:
    try:
        reader = PdfReader(uploaded_file)
        pages = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
        return "\n".join(pages).strip()
    except Exception as exc:
        st.error(f"تعذر قراءة ملف PDF: {exc}")
        return ""


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s#+.-]", " ", text)
    return text.strip()


def calculate_similarity(cv_text: str, job_text: str) -> float:
    if not cv_text.strip() or not job_text.strip():
        return 0.0
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1)
    matrix = vectorizer.fit_transform([cv_text, job_text])
    return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)


def find_skills(text: str) -> list[str]:
    normalized = normalize_text(text)
    found = []
    for skill in SKILLS:
        if re.search(rf"\b{re.escape(skill)}\b", normalized):
            found.append(skill.title())
    return sorted(set(found))


def keyword_gaps(cv_text: str, job_text: str, top_n: int = 12) -> list[str]:
    cv_words = set(re.findall(r"\b[a-zA-Z][a-zA-Z+#.-]{2,}\b", cv_text.lower()))
    job_words = re.findall(r"\b[a-zA-Z][a-zA-Z+#.-]{2,}\b", job_text.lower())
    counts = Counter(
        word for word in job_words
        if word not in STOP_WORDS and word not in cv_words
    )
    return [word.title() for word, _ in counts.most_common(top_n)]


def score_label(score: float) -> str:
    if score >= 75:
        return "توافق مرتفع"
    if score >= 50:
        return "توافق جيد"
    if score >= 30:
        return "توافق متوسط"
    return "توافق منخفض"


st.markdown('<div class="main-title">CareerMatch AI 🎯</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">حلّل سيرتك الذاتية مقابل الوصف الوظيفي واكتشف فرص التحسين.</div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("عن المشروع")
    st.write(
        "نسخة أولية تساعد الباحث عن عمل على قياس توافق سيرته الذاتية "
        "مع وظيفة محددة، واكتشاف المهارات والكلمات الناقصة."
    )
    st.info("لا يتم حفظ الملفات أو النصوص بعد انتهاء الجلسة.")

left, right = st.columns(2)

with left:
    st.subheader("1) ارفع السيرة الذاتية")
    uploaded_cv = st.file_uploader(
        "اختر ملف PDF",
        type=["pdf"],
        help="يفضل أن تكون السيرة الذاتية مكتوبة وليست صورة ممسوحة ضوئيًا.",
    )

with right:
    st.subheader("2) ألصق الوصف الوظيفي")
    job_description = st.text_area(
        "الوصف الوظيفي",
        height=240,
        placeholder="ألصق هنا المهام والمتطلبات والمهارات المطلوبة...",
    )

analyze = st.button("تحليل التوافق", type="primary", use_container_width=True)

if analyze:
    if not uploaded_cv:
        st.warning("ارفع السيرة الذاتية أولًا.")
        st.stop()

    if not job_description.strip():
        st.warning("ألصق الوصف الوظيفي أولًا.")
        st.stop()

    cv_text = extract_pdf_text(uploaded_cv)
    if not cv_text:
        st.error(
            "لم أتمكن من استخراج نص من السيرة. "
            "قد يكون الملف عبارة عن صورة؛ جرّب نسخة PDF نصية."
        )
        st.stop()

    score = calculate_similarity(cv_text, job_description)
    cv_skills = find_skills(cv_text)
    job_skills = find_skills(job_description)
    matching_skills = sorted(set(cv_skills) & set(job_skills))
    missing_skills = sorted(set(job_skills) - set(cv_skills))
    missing_keywords = keyword_gaps(cv_text, job_description)

    st.divider()
    st.subheader("نتيجة التحليل")

    c1, c2, c3 = st.columns(3)
    c1.metric("نسبة التوافق", f"{score:.0f}%")
    c2.metric("المهارات المتطابقة", len(matching_skills))
    c3.metric("المهارات الناقصة", len(missing_skills))

    st.progress(min(max(score / 100, 0.0), 1.0))
    st.success(f"التقييم العام: {score_label(score)}")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="result-card">', unsafe_allow_html=True)
        st.markdown("### ✅ المهارات المتطابقة")
        if matching_skills:
            st.write("، ".join(matching_skills))
        else:
            st.write("لم يتم اكتشاف مهارات مشتركة من القائمة الحالية.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="result-card">', unsafe_allow_html=True)
        st.markdown("### ⚠️ المهارات المطلوب تطويرها")
        if missing_skills:
            st.write("، ".join(missing_skills))
        else:
            st.write("لم يتم اكتشاف مهارات أساسية ناقصة من القائمة الحالية.")
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="result-card">', unsafe_allow_html=True)
    st.markdown("### 🔑 كلمات مهمة غير موجودة في السيرة")
    if missing_keywords:
        st.write("، ".join(missing_keywords))
    else:
        st.write("لا توجد فجوات واضحة في الكلمات المفتاحية.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="result-card">', unsafe_allow_html=True)
    st.markdown("### 💡 توصيات التحسين")
    recommendations = []

    if score < 50:
        recommendations.append(
            "عدّل الملخص المهني ليعكس مسمى الوظيفة والمهارات الأساسية المطلوبة."
        )
    if missing_skills:
        recommendations.append(
            "أضف المهارات التي تمتلكها فعلًا من قائمة المهارات الناقصة، "
            "مع مثال عملي يثبت استخدامها."
        )
    if missing_keywords:
        recommendations.append(
            "استخدم الكلمات المفتاحية المناسبة داخل الخبرات والمشاريع، "
            "ولا تضف أي مهارة لا تمتلكها."
        )
    recommendations.extend([
        "اكتب الإنجازات بالأرقام، مثل نسبة التحسن أو الوقت الذي تم توفيره.",
        "خصّص نسخة مختلفة من السيرة لكل وظيفة بدل إرسال نسخة عامة.",
    ])

    for item in recommendations:
        st.write(f"- {item}")
    st.markdown("</div>", unsafe_allow_html=True)

    report_df = pd.DataFrame({
        "البند": [
            "نسبة التوافق",
            "التقييم",
            "المهارات المتطابقة",
            "المهارات الناقصة",
            "الكلمات المفتاحية الناقصة",
        ],
        "النتيجة": [
            f"{score:.0f}%",
            score_label(score),
            "، ".join(matching_skills) or "لا يوجد",
            "، ".join(missing_skills) or "لا يوجد",
            "، ".join(missing_keywords) or "لا يوجد",
        ]
    })

    csv_data = report_df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "تحميل تقرير التحليل CSV",
        data=csv_data,
        file_name="careermatch_analysis.csv",
        mime="text/csv",
        use_container_width=True,
    )
