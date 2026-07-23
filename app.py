import html
import re
from collections import Counter
from datetime import datetime
from io import BytesIO

import pandas as pd
import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


st.set_page_config(
    page_title="CareerMatch AI | محلل توافق السيرة",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root {
        --primary: #5b5bd6;
        --primary-dark: #4040a8;
        --accent: #18a999;
        --surface: rgba(255,255,255,.82);
        --border: rgba(91,91,214,.16);
        --muted: #687385;
    }
    .stApp {
        background:
            radial-gradient(circle at 12% 8%, rgba(91,91,214,.12), transparent 28%),
            radial-gradient(circle at 88% 12%, rgba(24,169,153,.10), transparent 25%);
    }
    .block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1200px;}
    .hero {
        padding: 2rem 2.2rem;
        border-radius: 24px;
        background: linear-gradient(135deg, #3d3d9d 0%, #5b5bd6 58%, #18a999 135%);
        color: white;
        box-shadow: 0 18px 50px rgba(39,44,84,.18);
        margin-bottom: 1.4rem;
    }
    .hero h1 {font-size: clamp(2rem, 4vw, 3.25rem); margin: 0 0 .4rem; line-height: 1.1;}
    .hero p {font-size: 1.08rem; opacity: .92; margin: 0; max-width: 760px;}
    .eyebrow {font-size:.82rem; font-weight:700; letter-spacing:.08em; opacity:.78; margin-bottom:.55rem;}
    .glass-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 1.15rem 1.25rem;
        box-shadow: 0 10px 30px rgba(31,38,70,.07);
        margin-bottom: 1rem;
    }
    .section-title {font-size:1.15rem; font-weight:800; margin-bottom:.35rem;}
    .section-copy {color:var(--muted); font-size:.92rem; margin-bottom:.85rem;}
    .pill {
        display:inline-block; padding:.38rem .7rem; margin:.18rem .12rem;
        border-radius:999px; background:rgba(91,91,214,.10); color:#4545aa;
        border:1px solid rgba(91,91,214,.13); font-size:.88rem; font-weight:650;
    }
    .pill.good {background:rgba(24,169,153,.11); color:#087b70; border-color:rgba(24,169,153,.17);}
    .pill.warn {background:rgba(242,153,74,.12); color:#a85f16; border-color:rgba(242,153,74,.20);}
    .score-box {text-align:center; padding:1.15rem; border-radius:20px; background:linear-gradient(160deg,rgba(91,91,214,.10),rgba(24,169,153,.08)); border:1px solid var(--border);}
    .score-value {font-size:3.4rem; line-height:1; font-weight:900; color:#4b4bb7;}
    .score-label {font-weight:800; margin-top:.45rem;}
    .score-caption {color:var(--muted); font-size:.88rem; margin-top:.25rem;}
    .recommendation {padding:.8rem .95rem; border-right:4px solid var(--primary); background:rgba(91,91,214,.055); border-radius:12px; margin:.55rem 0;}
    .footer-note {text-align:center;color:var(--muted);font-size:.83rem;margin-top:2rem;}
    div[data-testid="stMetric"] {background:rgba(255,255,255,.72); border:1px solid var(--border); padding:1rem; border-radius:18px;}
    div.stButton > button {border-radius:14px; font-weight:800; min-height:3.1rem;}
    div[data-testid="stFileUploader"] {border-radius:16px;}
    </style>
    """,
    unsafe_allow_html=True,
)

SKILL_ALIASES = {
    "Excel": ["excel", "microsoft excel", "spreadsheets", "spreadsheet"],
    "Power BI": ["power bi", "powerbi", "dax"],
    "Tableau": ["tableau"],
    "SQL": ["sql", "mysql", "postgresql", "sql server", "t-sql"],
    "Python": ["python"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Matplotlib": ["matplotlib"],
    "Data Analysis": ["data analysis", "data analytics", "تحليل البيانات"],
    "Data Visualization": ["data visualization", "visualisation", "تصور البيانات", "عرض البيانات"],
    "Machine Learning": ["machine learning", "ml", "تعلم الآلة"],
    "Statistics": ["statistics", "statistical analysis", "الإحصاء", "تحليل إحصائي"],
    "Dashboards": ["dashboard", "dashboards", "لوحات المعلومات", "لوحة معلومات"],
    "Reporting": ["reporting", "reports", "report writing", "إعداد التقارير", "تقارير"],
    "Power Query": ["power query"],
    "Pivot Tables": ["pivot table", "pivot tables", "pivot"],
    "VLOOKUP / XLOOKUP": ["vlookup", "xlookup"],
    "Data Cleaning": ["data cleaning", "data cleansing", "تنظيف البيانات"],
    "ETL": ["etl", "extract transform load"],
    "Business Intelligence": ["business intelligence", "bi analyst", "ذكاء الأعمال"],
    "Streamlit": ["streamlit"],
    "Git / GitHub": ["git", "github", "version control"],
    "Microsoft Office": ["microsoft office", "ms office", "office 365"],
    "PowerPoint": ["powerpoint", "presentation"],
    "Communication": ["communication", "presentation skills", "التواصل"],
    "Teamwork": ["teamwork", "team player", "collaboration", "العمل الجماعي"],
    "Problem Solving": ["problem solving", "problem-solving", "حل المشكلات"],
    "Stakeholder Management": ["stakeholder management", "stakeholders", "أصحاب المصلحة"],
    "Project Management": ["project management", "إدارة المشاريع"],
    "Customer Service": ["customer service", "خدمة العملاء"],
    "Administration": ["administration", "administrative", "الإدارة", "إداري"],
    "English": ["english", "اللغة الإنجليزية"],
    "Arabic": ["arabic", "اللغة العربية"],
}

STOP_WORDS = {
    "and", "the", "with", "for", "from", "this", "that", "you", "your", "are", "will",
    "our", "have", "has", "job", "role", "work", "using", "into", "about", "who", "their",
    "they", "skills", "required", "experience", "years", "responsibilities", "requirements",
    "ability", "knowledge", "strong", "preferred", "including", "such", "other", "within",
    "على", "في", "من", "إلى", "عن", "مع", "هذه", "هذا", "التي", "الذي", "خبرة", "مهارات",
    "مطلوب", "العمل", "وظيفة", "المهام", "المتطلبات", "سنوات", "قدرة", "جيد", "جداً",
}

ACTION_VERBS = {
    "achieved", "analyzed", "automated", "built", "created", "designed", "developed", "delivered",
    "improved", "increased", "led", "managed", "optimized", "reduced", "reported", "implemented",
    "حللت", "أنشأت", "طورت", "حسنت", "قدت", "أدرت", "نفذت", "خفضت", "رفعت", "بنيت", "صممت",
}


def extract_pdf_text(uploaded_file) -> tuple[str, int]:
    try:
        reader = PdfReader(uploaded_file)
        text = "\n".join((page.extract_text() or "") for page in reader.pages).strip()
        return text, len(reader.pages)
    except Exception as exc:
        st.error(f"تعذر قراءة ملف PDF: {exc}")
        return "", 0


def normalize_text(text: str) -> str:
    text = text.lower().replace("–", "-").replace("—", "-")
    text = re.sub(r"\s+", " ", text)
    return re.sub(r"[^\w\s#+./-]", " ", text).strip()


def contains_alias(text: str, alias: str) -> bool:
    normalized_alias = normalize_text(alias)
    if re.search(r"[\u0600-\u06FF]", normalized_alias):
        return normalized_alias in text
    return bool(re.search(rf"(?<!\w){re.escape(normalized_alias)}(?!\w)", text))


def find_skills(text: str) -> list[str]:
    normalized = normalize_text(text)
    return sorted(
        skill for skill, aliases in SKILL_ALIASES.items()
        if any(contains_alias(normalized, alias) for alias in aliases)
    )


def calculate_semantic_similarity(cv_text: str, job_text: str) -> float:
    if not cv_text.strip() or not job_text.strip():
        return 0.0
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
    matrix = vectorizer.fit_transform([normalize_text(cv_text), normalize_text(job_text)])
    return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100)


def keyword_gaps(cv_text: str, job_text: str, top_n: int = 15) -> list[str]:
    cv_words = set(re.findall(r"\b[a-zA-Z][a-zA-Z+#./-]{2,}\b", cv_text.lower()))
    job_words = re.findall(r"\b[a-zA-Z][a-zA-Z+#./-]{2,}\b", job_text.lower())
    counts = Counter(w for w in job_words if w not in STOP_WORDS and w not in cv_words)
    return [word.title() for word, _ in counts.most_common(top_n)]


def cv_quality_score(cv_text: str) -> tuple[float, dict[str, bool]]:
    normalized = normalize_text(cv_text)
    checks = {
        "بيانات التواصل": bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", cv_text)) or bool(re.search(r"(?:\+?966|05)\d{8}", normalized)),
        "ملخص مهني": any(k in normalized for k in ["summary", "profile", "objective", "نبذة", "ملخص", "هدف مهني"]),
        "الخبرات": any(k in normalized for k in ["experience", "employment", "work history", "خبرة", "الخبرات"]),
        "التعليم": any(k in normalized for k in ["education", "academic", "university", "تعليم", "المؤهلات", "جامعة"]),
        "المهارات": any(k in normalized for k in ["skills", "technical skills", "مهارات"]),
        "إنجازات رقمية": bool(re.search(r"\b\d+(?:\.\d+)?%|\b\d+[+]\b|\b\d+\s*(?:hours|days|months|ساعة|يوم|شهر)", normalized)),
        "أفعال إنجاز": any(verb in normalized for verb in ACTION_VERBS),
    }
    return round(sum(checks.values()) / len(checks) * 100, 1), checks


def calculate_scores(cv_text: str, job_text: str) -> dict[str, float]:
    cv_skills = set(find_skills(cv_text))
    job_skills = set(find_skills(job_text))
    skill_score = (len(cv_skills & job_skills) / len(job_skills) * 100) if job_skills else 50.0
    semantic_score = calculate_semantic_similarity(cv_text, job_text)
    quality_score, _ = cv_quality_score(cv_text)
    keyword_score = min(100.0, semantic_score * 1.45)
    overall = (skill_score * 0.45) + (keyword_score * 0.35) + (quality_score * 0.20)
    return {
        "overall": round(overall, 1),
        "skills": round(skill_score, 1),
        "keywords": round(keyword_score, 1),
        "quality": round(quality_score, 1),
        "semantic": round(semantic_score, 1),
    }


def score_label(score: float) -> tuple[str, str]:
    if score >= 80:
        return "توافق ممتاز", "سيرتك قريبة جدًا من متطلبات الوظيفة. راجع التفاصيل الصغيرة قبل التقديم."
    if score >= 65:
        return "توافق جيد جدًا", "لديك أساس قوي، وبعض التحسينات المحددة قد ترفع فرص المرور عبر أنظمة ATS."
    if score >= 50:
        return "توافق متوسط", "السيرة مناسبة جزئيًا، لكنها تحتاج تخصيصًا أوضح لهذه الوظيفة."
    return "توافق منخفض", "يفضل إعادة صياغة السيرة وربط الخبرات والمهارات مباشرة بمتطلبات الوظيفة."


def pills(items: list[str], kind: str = "") -> str:
    if not items:
        return '<span style="color:#687385">لا توجد عناصر مكتشفة.</span>'
    css = f"pill {kind}".strip()
    return "".join(f'<span class="{css}">{html.escape(item)}</span>' for item in items)


def build_recommendations(scores, missing_skills, missing_keywords, quality_checks):
    recs = []
    if scores["overall"] < 65:
        recs.append("ابدأ الملخص المهني بمسمى الوظيفة المستهدفة، ثم أبرز أقوى مهارتين أو ثلاث مهارات مطلوبة.")
    if missing_skills:
        recs.append("أضف فقط المهارات التي تمتلكها فعلًا من الفجوات المكتشفة، واربط كل مهارة بمشروع أو إنجاز واضح.")
    if missing_keywords:
        recs.append("وزّع الكلمات المفتاحية المهمة داخل الملخص والخبرات والمشاريع بصورة طبيعية، بدل جمعها في قائمة منفصلة فقط.")
    if not quality_checks.get("إنجازات رقمية"):
        recs.append("حوّل المهام إلى إنجازات رقمية: نسبة تحسن، حجم بيانات، وقت تم توفيره، أو عدد تقارير ولوحات تم إنشاؤها.")
    if not quality_checks.get("أفعال إنجاز"):
        recs.append("ابدأ نقاط الخبرة بأفعال قوية مثل: حللت، طورت، أنشأت، حسّنت، أتمتت، قدت، أو نفذت.")
    if not quality_checks.get("ملخص مهني"):
        recs.append("أضف ملخصًا مهنيًا من 3–4 أسطر يوضح تخصصك، أدواتك، وأثر أعمالك.")
    recs.append("حافظ على تنسيق بسيط يدعم ATS: عناوين واضحة، خط مقروء، ومن دون جداول معقدة أو صور داخل السيرة.")
    recs.append("راجع الوصف الوظيفي قبل الإرسال، وخصص نسخة مستقلة من السيرة لكل فرصة مهمة.")
    return recs[:7]


def build_html_report(scores, label, caption, matching, missing, keywords, recs, checks, job_title):
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    rows = "".join(
        f"<tr><td>{html.escape(k)}</td><td>{'موجود' if v else 'يحتاج تحسين'}</td></tr>"
        for k, v in checks.items()
    )
    recommendations = "".join(f"<li>{html.escape(r)}</li>" for r in recs)
    return f"""<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CareerMatch AI Report</title><style>
body{{font-family:Arial,Tahoma,sans-serif;background:#f5f7fb;color:#1f2937;margin:0;padding:32px}}.page{{max-width:900px;margin:auto;background:white;border-radius:22px;padding:34px;box-shadow:0 16px 50px #dfe3ef}}
h1{{margin:0;color:#4545aa}}.sub{{color:#667085}}.score{{font-size:56px;font-weight:900;color:#4b4bb7}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}.card{{border:1px solid #e4e7ec;border-radius:14px;padding:16px;margin:14px 0}}.pill{{display:inline-block;background:#eeeefd;color:#4545aa;border-radius:999px;padding:7px 10px;margin:3px}}table{{width:100%;border-collapse:collapse}}td{{padding:10px;border-bottom:1px solid #eee}}li{{margin:9px 0}}@media(max-width:700px){{.grid{{grid-template-columns:1fr}}}}
</style></head><body><main class="page"><h1>CareerMatch AI</h1><p class="sub">تقرير توافق السيرة الذاتية مع {html.escape(job_title or 'الوظيفة المستهدفة')} — {generated_at}</p>
<div class="card"><div class="score">{scores['overall']:.0f}%</div><h2>{html.escape(label)}</h2><p>{html.escape(caption)}</p></div>
<div class="grid"><div class="card"><b>تغطية المهارات</b><h2>{scores['skills']:.0f}%</h2></div><div class="card"><b>توافق الكلمات</b><h2>{scores['keywords']:.0f}%</h2></div><div class="card"><b>جودة السيرة</b><h2>{scores['quality']:.0f}%</h2></div></div>
<div class="card"><h2>المهارات المتطابقة</h2>{''.join(f'<span class="pill">{html.escape(x)}</span>' for x in matching) or 'لا يوجد'}</div>
<div class="card"><h2>المهارات الناقصة</h2>{''.join(f'<span class="pill">{html.escape(x)}</span>' for x in missing) or 'لا يوجد'}</div>
<div class="card"><h2>الكلمات المفتاحية المقترحة</h2>{''.join(f'<span class="pill">{html.escape(x)}</span>' for x in keywords) or 'لا يوجد'}</div>
<div class="card"><h2>فحص بنية السيرة</h2><table>{rows}</table></div>
<div class="card"><h2>خطة التحسين</h2><ol>{recommendations}</ol></div>
<p class="sub">ملاحظة: النتيجة إرشادية وليست ضمانًا للقبول، ولا تضف أي مهارة أو خبرة غير حقيقية.</p></main></body></html>"""


st.markdown(
    """
    <section class="hero">
      <div class="eyebrow">AI-ASSISTED CV MATCHING</div>
      <h1>CareerMatch AI 🎯</h1>
      <p>حلّل توافق سيرتك الذاتية مع الوصف الوظيفي، اكتشف فجوات المهارات والكلمات المفتاحية، واحصل على خطة تحسين عملية قبل التقديم.</p>
    </section>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## CareerMatch AI")
    st.caption("مساعد ذكي لتخصيص السيرة الذاتية")
    st.markdown("---")
    st.markdown("### كيف يعمل؟")
    st.write("1. يقرأ نص السيرة من PDF.")
    st.write("2. يقارن المهارات والكلمات بالوصف الوظيفي.")
    st.write("3. يفحص جودة بنية السيرة.")
    st.write("4. ينشئ توصيات وتقريرًا قابلًا للتحميل.")
    st.markdown("---")
    st.info("🔒 تتم المعالجة داخل جلسة التطبيق، ولا يحفظ التطبيق ملفاتك بعد انتهاء الجلسة.")
    st.warning("النتيجة إرشادية ولا تمثل قرار جهة التوظيف أو نظام ATS بعينه.")

input_tab, guide_tab = st.tabs(["🚀 ابدأ التحليل", "📘 إرشادات الاستخدام"])

with guide_tab:
    st.markdown("### للحصول على نتيجة أدق")
    st.write("- استخدم سيرة PDF نصية، وليست صورة ممسوحة ضوئيًا.")
    st.write("- ألصق الوصف الوظيفي كاملًا، خصوصًا قسم المهارات والمتطلبات.")
    st.write("- لا تضف مهارات لا تمتلكها؛ استخدم النتائج لتحسين الصياغة فقط.")
    st.write("- الأفضل تخصيص سيرة مستقلة لكل وظيفة مهمة.")

with input_tab:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-title">بيانات الوظيفة</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-copy">أضف المسمى الوظيفي اختياريًا لتظهر التقارير بصورة أوضح.</div>', unsafe_allow_html=True)
    job_title = st.text_input("المسمى الوظيفي المستهدف", placeholder="مثال: Data Analyst | محلل بيانات")
    st.markdown('</div>', unsafe_allow_html=True)

    left, right = st.columns(2, gap="large")
    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">1) السيرة الذاتية</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-copy">ارفع ملف PDF نصيًا، بحد أقصى 10 ميجابايت.</div>', unsafe_allow_html=True)
        uploaded_cv = st.file_uploader("اختر السيرة الذاتية", type=["pdf"], label_visibility="collapsed")
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-title">2) الوصف الوظيفي</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-copy">ألصق المهام والمتطلبات والمهارات المطلوبة كاملة.</div>', unsafe_allow_html=True)
        job_description = st.text_area(
            "الوصف الوظيفي",
            height=210,
            placeholder="ألصق هنا الوصف الوظيفي الكامل...",
            label_visibility="collapsed",
        )
        st.markdown('</div>', unsafe_allow_html=True)

    analyze = st.button("تحليل التوافق الآن", type="primary", use_container_width=True, icon="🔍")

if analyze:
    if not uploaded_cv:
        st.warning("يرجى رفع السيرة الذاتية أولًا.")
        st.stop()
    if uploaded_cv.size > 10 * 1024 * 1024:
        st.error("حجم الملف أكبر من 10 ميجابايت. استخدم نسخة أصغر.")
        st.stop()
    if len(job_description.strip()) < 80:
        st.warning("الوصف الوظيفي قصير جدًا. ألصق الوصف كاملًا لتحصل على نتيجة أكثر دقة.")
        st.stop()

    with st.spinner("جاري قراءة السيرة وتحليل التوافق..."):
        cv_text, page_count = extract_pdf_text(uploaded_cv)
        if len(cv_text.strip()) < 100:
            st.error("لم أتمكن من استخراج نص كافٍ من السيرة. غالبًا الملف صورة ممسوحة؛ استخدم نسخة PDF نصية.")
            st.stop()

        scores = calculate_scores(cv_text, job_description)
        cv_skills = find_skills(cv_text)
        job_skills = find_skills(job_description)
        matching_skills = sorted(set(cv_skills) & set(job_skills))
        missing_skills = sorted(set(job_skills) - set(cv_skills))
        extra_skills = sorted(set(cv_skills) - set(job_skills))
        missing_keywords = keyword_gaps(cv_text, job_description)
        _, quality_checks = cv_quality_score(cv_text)
        label, caption = score_label(scores["overall"])
        recommendations = build_recommendations(scores, missing_skills, missing_keywords, quality_checks)

    st.divider()
    st.markdown("## نتيجة التحليل")

    score_col, details_col = st.columns([1, 2.2], gap="large")
    with score_col:
        st.markdown(
            f'<div class="score-box"><div class="score-value">{scores["overall"]:.0f}%</div><div class="score-label">{label}</div><div class="score-caption">{caption}</div></div>',
            unsafe_allow_html=True,
        )
        st.progress(scores["overall"] / 100)

    with details_col:
        m1, m2, m3 = st.columns(3)
        m1.metric("تغطية المهارات", f'{scores["skills"]:.0f}%')
        m2.metric("توافق الكلمات", f'{scores["keywords"]:.0f}%')
        m3.metric("جودة السيرة", f'{scores["quality"]:.0f}%')
        st.caption(f"تم تحليل {page_count} صفحة، واكتشاف {len(cv_skills)} مهارة في السيرة و{len(job_skills)} مهارة في الوصف الوظيفي.")

    st.markdown("### تفاصيل التوافق")
    tab1, tab2, tab3, tab4 = st.tabs(["✅ المتطابق", "⚠️ الفجوات", "🔑 الكلمات", "📋 فحص السيرة"])
    with tab1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("#### المهارات المتطابقة")
        st.markdown(pills(matching_skills, "good"), unsafe_allow_html=True)
        if extra_skills:
            st.markdown("#### مهارات إضافية لديك")
            st.markdown(pills(extra_skills), unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    with tab2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("#### مهارات وردت في الوظيفة ولم تُكتشف في السيرة")
        st.markdown(pills(missing_skills, "warn"), unsafe_allow_html=True)
        st.caption("أضف المهارة فقط إن كنت تمتلكها فعلًا، مع دليل من مشروع أو خبرة.")
        st.markdown('</div>', unsafe_allow_html=True)
    with tab3:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown("#### كلمات متكررة في الوصف وغير ظاهرة في السيرة")
        st.markdown(pills(missing_keywords, "warn"), unsafe_allow_html=True)
        st.caption("هذه الكلمات مقترحات صياغية وليست مهارات مؤكدة.")
        st.markdown('</div>', unsafe_allow_html=True)
    with tab4:
        check_df = pd.DataFrame(
            [{"العنصر": k, "الحالة": "✅ موجود" if v else "⚠️ يحتاج تحسين"} for k, v in quality_checks.items()]
        )
        st.dataframe(check_df, use_container_width=True, hide_index=True)

    st.markdown("### خطة تحسين مرتبة")
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    for idx, item in enumerate(recommendations, start=1):
        st.markdown(f'<div class="recommendation"><b>{idx}.</b> {html.escape(item)}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    summary_df = pd.DataFrame({
        "المؤشر": ["النتيجة الإجمالية", "تغطية المهارات", "توافق الكلمات", "جودة السيرة", "التقييم"],
        "النتيجة": [f'{scores["overall"]:.0f}%', f'{scores["skills"]:.0f}%', f'{scores["keywords"]:.0f}%', f'{scores["quality"]:.0f}%', label],
    })
    details_df = pd.DataFrame({
        "الفئة": ["مهارات متطابقة", "مهارات ناقصة", "مهارات إضافية", "كلمات مفتاحية مقترحة"],
        "العناصر": ["، ".join(matching_skills) or "لا يوجد", "، ".join(missing_skills) or "لا يوجد", "، ".join(extra_skills) or "لا يوجد", "، ".join(missing_keywords) or "لا يوجد"],
    })
    csv_buffer = BytesIO()
    combined = pd.concat([summary_df, pd.DataFrame([{}]), details_df], ignore_index=True)
    csv_data = combined.to_csv(index=False).encode("utf-8-sig")
    html_report = build_html_report(scores, label, caption, matching_skills, missing_skills, missing_keywords, recommendations, quality_checks, job_title)

    st.markdown("### تحميل التقرير")
    d1, d2 = st.columns(2)
    with d1:
        st.download_button("تحميل تقرير CSV", data=csv_data, file_name="careermatch_analysis.csv", mime="text/csv", use_container_width=True, icon="⬇️")
    with d2:
        st.download_button("تحميل تقرير HTML احترافي", data=html_report.encode("utf-8"), file_name="careermatch_report.html", mime="text/html", use_container_width=True, icon="📄")

st.markdown('<div class="footer-note">CareerMatch AI — استخدم التحليل لتطوير عرضك المهني بصدق ووضوح.</div>', unsafe_allow_html=True)
