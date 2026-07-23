import streamlit as st
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="CareerMatch AI", page_icon="🎯", layout="wide")

st.markdown("""
<style>
.main{background:#f8fafc;}
.box{padding:15px;border-radius:12px;background:#f1f5f9;margin-bottom:10px;}
</style>
""", unsafe_allow_html=True)

st.title("🎯 CareerMatch AI")
st.caption("Analyze your CV against any job description using AI-inspired matching.")

cv=st.file_uploader("Upload your CV (PDF)",type="pdf")
job=st.text_area("Paste Job Description",height=220)

def pdf_text(f):
    reader=PdfReader(f)
    return "\n".join([(p.extract_text() or "") for p in reader.pages])

if st.button("Analyze"):
    if not cv or not job:
        st.warning("Please upload a CV and paste a job description.")
        st.stop()
    cvtxt=pdf_text(cv)
    vec=TfidfVectorizer()
    X=vec.fit_transform([cvtxt,job])
    score=cosine_similarity(X[0:1],X[1:2])[0][0]*100

    c1,c2,c3,c4=st.columns(4)
    c1.metric("🎯 Match",f"{score:.0f}%")
    c2.metric("⭐ ATS",f"{min(100,int(score+12))}%")
    c3.metric("📄 CV Pages",len(PdfReader(cv).pages))
    c4.metric("🤖 Status","Done")

    st.progress(score/100)

    st.subheader("Executive Summary")
    st.success(f"""
Overall Match Score: **{score:.0f}%**

### Recommendations
- Tailor your CV for this role.
- Add measurable achievements.
- Include keywords from the job description.
- Highlight your technical projects.
- Keep formatting clean and ATS-friendly.
""")

    st.subheader("Suggested Interview Questions")
    qs=[
    "Tell me about yourself.",
    "Why are you interested in this role?",
    "Describe a data analysis project you worked on.",
    "How do you clean messy data?",
    "Explain SQL JOINs.",
    "How do you build dashboards?"
    ]
    for q in qs:
        st.write("•",q)

    st.download_button("Download Summary",data=f"Match Score: {score:.0f}%",file_name="summary.txt")
