# DAK Resume AI

An AI-powered resume review app built with Streamlit, Google Gemini, and PyPDF.

## Features
- Upload a PDF resume
- Paste a target job description
- Extract text from the PDF
- Calculate a transparent keyword-overlap estimate (not an official ATS score)
- Generate an AI review with strengths, missing keywords, bullet rewrites, and improvement steps
- Download the review as Markdown

## Run locally
1. Install Python.
2. Install dependencies:
   `pip install -r requirements.txt`
3. Create `.streamlit/secrets.toml` and add:
   `GEMINI_API_KEY = "your_real_key"`
4. Run:
   `streamlit run app.py`

## Deploy on Streamlit Community Cloud
1. Upload `app.py`, `requirements.txt`, and this README to a GitHub repository.
2. Create a Streamlit app connected to that repository.
3. In Streamlit Cloud, open app settings → Secrets.
4. Add `GEMINI_API_KEY = "your_real_key"` and save.
5. Reboot the app.

Never commit your real API key to GitHub.
