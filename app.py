import streamlit as st
from pypdf import PdfReader
from google import genai
from google.genai import types
import re

st.set_page_config(
    page_title="DAK Resume AI | Danish Amir Khan",
    page_icon="📄",
    layout="wide"
)

st.markdown("""
<style>
.block-container {max-width: 1050px; padding-top: 2rem; padding-bottom: 4rem;}
.brand {text-align:center; font-size:2.35rem; font-weight:800; margin-bottom:0;}
.tagline {text-align:center; color:gray; margin-bottom:1.5rem;}
.small-note {color:gray; font-size:0.85rem;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="brand">📄 DAK Resume AI</div>', unsafe_allow_html=True)
st.markdown('<div class="tagline">Resume insights powered by AI · By Danish Amir Khan</div>', unsafe_allow_html=True)

with st.sidebar:
    st.title("✨ DAK Resume AI")
    st.caption("Your AI-powered resume review tool")
    st.divider()
    st.write("**How it works**")
    st.write("1. Upload a PDF resume")
    st.write("2. Paste a job description")
    st.write("3. Get an AI review and improvement plan")
    st.divider()
    st.caption("Powered by Google Gemini")
    st.caption("Your resume is processed for this analysis and is not stored by this app.")

def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages).strip()

def simple_keyword_match(resume_text, job_text):
    # A transparent keyword overlap estimate, not an official ATS score.
    words = lambda s: set(re.findall(r"[a-zA-Z][a-zA-Z+#.]{1,}", s.lower()))
    job_words = words(job_text)
    resume_words = words(resume_text)
    stop = {
        "the","and","for","with","you","your","our","are","will","this","that",
        "from","have","has","who","what","when","where","how","can","all","any",
        "job","role","work","workings","years","year","into","their","they",
        "about","using","use","ability","skills","experience","required",
        "preferred","candidate","team","strong","good","plus"
    }
    keywords = job_words - stop
    if not keywords:
        return 0, []
    matched = sorted(keywords & resume_words)
    score = round(len(matched) / len(keywords) * 100)
    missing = sorted(keywords - resume_words)
    return min(score, 100), missing[:20]

def get_ai_review(resume_text, job_text, api_key):
    client = genai.Client(api_key=api_key)
    prompt = f"""
You are a careful resume reviewer. Review the resume against the job description.
Be honest, specific, supportive, and concise. Do not invent qualifications or
claim that a score guarantees ATS selection. Do not infer protected attributes.

Return these sections in Markdown:
## Overall assessment
## Strong points
## Skills and keywords that appear to be missing
## Experience and project improvements
## Specific bullet-point rewrites
## Suggested learning priorities
## Final action checklist

Only suggest edits supported by the candidate's actual information. If details
are missing, use placeholders such as [add measurable result] rather than
making up facts.

RESUME:
{resume_text[:18000]}

JOB DESCRIPTION:
{job_text[:10000]}
"""
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.3)
    )
    return response.text or "The AI returned an empty response. Please try again."

left, right = st.columns([1, 1])

with left:
    st.subheader("1. Upload your resume")
    resume_file = st.file_uploader(
        "Choose a PDF resume",
        type=["pdf"],
        help="Use a text-based PDF. Scanned image-only PDFs may not extract correctly."
    )

with right:
    st.subheader("2. Add the target job")
    job_description = st.text_area(
        "Paste the job description",
        height=190,
        placeholder="Paste the full job description here..."
    )

st.info("For a meaningful comparison, include the complete job description. Your resume is sent to Google Gemini for AI analysis when you press Analyze.")

if st.button("✨ Analyze My Resume", type="primary", use_container_width=True):
    if resume_file is None:
        st.error("Please upload your resume PDF first.")
        st.stop()
    if not job_description.strip():
        st.error("Please paste a job description first.")
        st.stop()

    try:
        with st.spinner("Reading your resume..."):
            resume_text = extract_pdf_text(resume_file)

        if len(resume_text) < 80:
            st.error("I couldn't extract enough text. Please upload a text-based PDF instead of a scanned image.")
            st.stop()

        api_key = st.secrets.get("GEMINI_API_KEY", "")
        if not api_key:
            st.error("Gemini API key is missing. Add GEMINI_API_KEY in Streamlit Cloud → Settings → Secrets.")
            st.stop()

        score, missing_keywords = simple_keyword_match(resume_text, job_description)

        with st.spinner("DAK Resume AI is reviewing your resume..."):
            review = get_ai_review(resume_text, job_description, api_key)

        st.success("Your resume review is ready!")

        st.subheader("📊 Job-description keyword overlap")
        metric_col1, metric_col2 = st.columns(2)
        metric_col1.metric("Keyword overlap estimate", f"{score}%")
        metric_col2.metric("Potential missing terms", len(missing_keywords))

        st.caption("This is a simple keyword-overlap estimate, not a certified ATS score or a prediction of hiring success.")

        if missing_keywords:
            st.markdown("**Terms not found in the resume text**")
            st.write(", ".join(missing_keywords))
            st.caption("Some terms may not be relevant. Only add skills you genuinely have.")

        st.divider()
        st.subheader("🧠 AI Resume Review")
        st.markdown(review)

        st.download_button(
            "⬇️ Download review as Markdown",
            data=review,
            file_name="DAK_Resume_AI_Review.md",
            mime="text/markdown",
            use_container_width=True
        )

    except Exception as e:
        st.error(f"Something went wrong: {type(e).__name__}: {e}")
        st.caption("Check that your PDF is readable and your Gemini API key is configured correctly.")

st.divider()
st.caption("DAK Resume AI is an assistance tool. Review all suggestions yourself. Never add skills, projects, or experience you do not actually have.")
