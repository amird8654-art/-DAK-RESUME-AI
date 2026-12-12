
import streamlit as st
import re
from pypdf import PdfReader
from google import genai


# ---------------------------------
# DAK RESUME AI CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="DAK Resume AI | Danish Amir Khan",
    page_icon="📄",
    layout="wide"
)


# ---------------------------------
# MODERN UI STYLING
# ---------------------------------

st.markdown("""
<style>

.block-container {
    max-width: 1050px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

[data-testid="stSidebar"] {
    border-right: 1px solid rgba(128,128,128,0.2);
}

.brand {
    text-align: center;
    font-size: 2.5rem;
    font-weight: 800;
    margin-bottom: 0;
}

.tagline {
    text-align: center;
    color: gray;
    margin-bottom: 2rem;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------
# HEADER
# ---------------------------------

st.markdown(
    '<div class="brand">📄 DAK Resume AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="tagline">'
    'AI-Powered Resume Analyzer | By Danish Amir Khan'
    '</div>',
    unsafe_allow_html=True
)


# ---------------------------------
# GEMINI CONFIGURATION
# ---------------------------------

@st.cache_resource
def get_gemini_client():

    api_key = st.secrets.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing from Streamlit Secrets."
        )

    return genai.Client(api_key=api_key)


try:
    client = get_gemini_client()

except Exception as error:
    st.error(
        f"Gemini initialization error: "
        f"{type(error).__name__}: {error}"
    )
    st.stop()


# Read model name from Streamlit Secrets
MODEL_NAME = st.secrets.get(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


# ---------------------------------
# PDF TEXT EXTRACTION
# ---------------------------------

def extract_pdf_text(uploaded_file):

    reader = PdfReader(uploaded_file)

    pages = []

    for page in reader.pages:

        text = page.extract_text() or ""

        pages.append(text)

    return "\n".join(pages).strip()


# ---------------------------------
# KEYWORD MATCHING
# ---------------------------------

def keyword_analysis(resume_text, job_text):

    def extract_words(text):

        return set(
            re.findall(
                r"[a-zA-Z][a-zA-Z+#.]{1,}",
                text.lower()
            )
        )

    stop_words = {
        "the", "and", "for", "with", "you",
        "your", "our", "are", "will", "this",
        "that", "from", "have", "has", "who",
        "what", "when", "where", "how", "can",
        "all", "any", "job", "role", "work",
        "years", "year", "their", "they",
        "about", "using", "use", "ability",
        "skills", "experience", "required",
        "preferred", "candidate", "team",
        "strong", "good", "plus"
    }

    resume_words = extract_words(resume_text)

    job_words = extract_words(job_text)

    keywords = job_words - stop_words

    if not keywords:
        return 0, [], []

    matched = sorted(
        keywords.intersection(resume_words)
    )

    missing = sorted(
        keywords.difference(resume_words)
    )

    score = round(
        len(matched) / len(keywords) * 100
    )

    return score, matched, missing


# ---------------------------------
# GEMINI AI RESUME REVIEW
# ---------------------------------

def get_ai_review(resume_text, job_text):

    prompt = f"""
You are DAK Resume AI, a professional AI resume reviewer.

Analyze the candidate's resume against the provided job description.

Give honest, detailed, beginner-friendly and practical feedback.

Do not invent skills, qualifications, achievements or experience.

Do not guarantee job selection or ATS success.

Use the following format:

## 1. Overall Resume Assessment

Explain the resume's strengths and weaknesses.

## 2. Technical Skills Analysis

Identify relevant technical skills already present.

## 3. Missing Skills and Keywords

Identify relevant skills mentioned in the job description
that are not clearly present in the resume.

## 4. Project Analysis

Explain how the candidate can improve project descriptions.

## 5. Experience Analysis

Review the candidate's experience and suggest improvements.

## 6. Resume Improvement Suggestions

Give specific actionable recommendations.

## 7. Better Resume Bullet Points

Rewrite suitable bullet points based only on the
candidate's actual information.

Use placeholders where measurable results are missing.

## 8. Final Recommendations

Provide a practical checklist.

-------------------------
CANDIDATE RESUME:
-------------------------

{resume_text[:18000]}

-------------------------
JOB DESCRIPTION:
-------------------------

{job_text[:10000]}

"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or "No response received from Gemini."


# ---------------------------------
# SIDEBAR
# ---------------------------------

with st.sidebar:

    st.title("✨ DAK Resume AI")

    st.caption("By Danish Amir Khan")

    st.divider()

    st.write("### Features")

    st.write("📄 Resume PDF scanning")

    st.write("🎯 Job description matching")

    st.write("🔍 Missing keyword detection")

    st.write("🧠 AI resume feedback")

    st.write("💡 Improvement suggestions")

    st.divider()

    st.caption("Powered by Google Gemini")

    st.caption(f"Model: {MODEL_NAME}")


# ---------------------------------
# MAIN APPLICATION
# ---------------------------------

st.subheader("Analyze Your Resume")

st.write(
    "Upload your resume and paste a job description "
    "to receive an AI-powered analysis."
)

col1, col2 = st.columns(2)

with col1:

    st.markdown("### 1. Upload Resume")

    resume_file = st.file_uploader(
        "Choose your PDF resume",
        type=["pdf"]
    )


with col2:

    st.markdown("### 2. Job Description")

    job_description = st.text_area(
        "Paste the job description",
        height=200,
        placeholder="Paste the complete job description here..."
    )


st.info(
    "For better results, provide the complete job description "
    "and a readable, text-based PDF resume."
)


# ---------------------------------
# ANALYZE BUTTON
# ---------------------------------

if st.button(
    "✨ Analyze My Resume",
    type="primary",
    use_container_width=True
):

    if resume_file is None:

        st.error("Please upload your resume PDF.")

        st.stop()


    if not job_description.strip():

        st.error("Please enter a job description.")

        st.stop()


    try:

        # Extract PDF text

        with st.spinner("Reading your resume..."):

            resume_text = extract_pdf_text(resume_file)


        if len(resume_text) < 80:

            st.error(
                "Not enough text could be extracted. "
                "Please upload a text-based PDF."
            )

            st.stop()


        # Keyword analysis

        with st.spinner("Analyzing resume keywords..."):

            score, matched, missing = keyword_analysis(
                resume_text,
                job_description
            )


        # Gemini analysis

        with st.spinner(
            f"DAK Resume AI is analyzing using {MODEL_NAME}..."
        ):

            review = get_ai_review(
                resume_text,
                job_description
            )


        # ---------------------------------
        # RESULTS
        # ---------------------------------

        st.success("Resume analysis completed!")

        st.divider()

        st.subheader("📊 Resume Analysis Dashboard")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Keyword Overlap",
            f"{score}%"
        )

        col2.metric(
            "Matched Keywords",
            len(matched)
        )

        col3.metric(
            "Potential Missing Keywords",
            len(missing)
        )


        st.progress(score / 100)

        st.caption(
            "Keyword overlap is an estimate, not an official "
            "ATS score or a prediction of hiring success."
        )


        # ---------------------------------
        # MATCHED KEYWORDS
        # ---------------------------------

        st.subheader("✅ Matched Keywords")

        if matched:

            st.write(", ".join(matched))

        else:

            st.write("No matching keywords found.")


        # ---------------------------------
        # MISSING KEYWORDS
        # ---------------------------------

        st.subheader("⚠️ Potential Missing Keywords")

        if missing:

            st.write(", ".join(missing[:30]))

            st.caption(
                "Only add skills that you genuinely possess."
            )

        else:

            st.success(
                "No missing keywords detected by this simple comparison."
            )


        st.divider()


        # ---------------------------------
        # AI REVIEW
        # ---------------------------------

        st.subheader("🧠 DAK AI Resume Review")

        st.markdown(review)


        # ---------------------------------
        # DOWNLOAD REPORT
        # ---------------------------------

        st.download_button(
            label="⬇️ Download AI Review",
            data=review,
            file_name="DAK_Resume_AI_Review.md",
            mime="text/markdown",
            use_container_width=True
        )


    except Exception as error:

        st.error(
            f"Something went wrong: "
            f"{type(error).__name__}: {error}"
        )


# ---------------------------------
# FOOTER
# ---------------------------------

st.divider()

st.caption(
    "© 2026 DAK Resume AI | Created by Danish Amir Khan"
)

st.caption(
    "AI-generated suggestions should be reviewed before "
    "making changes to your resume."
)
