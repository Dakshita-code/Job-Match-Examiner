# app.py
# main Streamlit app — UI, file handling, and orchestration
# NLP logic is in analyzer.py
#
# run with: streamlit run app.py

import streamlit as st
import PyPDF2
import io
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from analyzer import extract_skills, get_recommendations, get_missing_skills

st.set_page_config(
    page_title="AI Job Match Explainer",
    page_icon="🎯",
    layout="wide"
)

st.markdown("""
<style>
  .main { background-color: #f8f9fa; }
  .score-box {
    background: #1a1a2e; color: white;
    border-radius: 12px; padding: 30px;
    text-align: center;
  }
  .score-num { font-size: 3.5rem; font-weight: 800; color: #00d4aa; }
  .score-lbl { font-size: 0.9rem; color: #aaa; margin-top: 4px; }
  .tag {
    display: inline-block; background: #e8f5e9; color: #2e7d32;
    border-radius: 20px; padding: 4px 12px;
    margin: 3px; font-size: 0.82rem; font-weight: 500;
  }
  .tag-miss { background: #fdecea; color: #c62828; }
  .rec-card {
    background: white; border-left: 4px solid #00d4aa;
    border-radius: 6px; padding: 12px 16px;
    margin: 8px 0; font-size: 0.88rem;
    box-shadow: 0 1px 3px rgba(0,0,0,.07);
  }
</style>
""", unsafe_allow_html=True)

st.markdown("# 🎯 AI Job Match Explainer")
st.markdown("Upload your resume and paste a job description. Get a match score, skill gaps, and specific recommendations.")
st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📄 Your Resume")
    uploaded = st.file_uploader("Upload PDF resume", type=["pdf"])
    resume_text = ""
    if uploaded:
        reader = PyPDF2.PdfReader(io.BytesIO(uploaded.read()))
        resume_text = " ".join(page.extract_text() or "" for page in reader.pages)
        st.success(f"✅ Loaded — {len(resume_text.split())} words extracted")

with col2:
    st.markdown("### 📋 Job Description")
    job_text = st.text_area(
        "Paste the full job description here",
        height=220,
        placeholder="Copy and paste the job posting..."
    )

if st.button("🔍 Analyze Match", use_container_width=True, type="primary"):
    if not resume_text:
        st.error("Upload your resume PDF first.")
    elif not job_text.strip():
        st.error("Paste a job description.")
    else:
        with st.spinner("Running analysis..."):

            # TF-IDF + cosine similarity for overall match score
            vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            tfidf = vectorizer.fit_transform([resume_text, job_text])
            score = round(float(cosine_similarity(tfidf[0], tfidf[1])[0][0]) * 100, 1)

            # skill-level breakdown on top of the score
            resume_skills = extract_skills(resume_text)
            job_skills    = extract_skills(job_text)
            strong        = resume_skills & job_skills
            missing       = get_missing_skills(resume_skills, job_skills)
            recs          = get_recommendations(score, missing, resume_text)

        st.markdown("---")

        # score cards
        s1, s2, s3 = st.columns(3)
        with s1:
            color = "#00d4aa" if score >= 70 else "#f4a261" if score >= 45 else "#e63946"
            st.markdown(f"""
            <div class="score-box">
              <div class="score-num" style="color:{color}">{score}%</div>
              <div class="score-lbl">Overall Match Score</div>
            </div>""", unsafe_allow_html=True)
        with s2:
            st.markdown(f"""
            <div class="score-box">
              <div class="score-num">{len(strong)}</div>
              <div class="score-lbl">Matching Skills</div>
            </div>""", unsafe_allow_html=True)
        with s3:
            st.markdown(f"""
            <div class="score-box">
              <div class="score-num" style="color:#f4a261">{len(missing)}</div>
              <div class="score-lbl">Skills to Add</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # skill breakdown
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("### ✅ Strong Alignment")
            if strong:
                st.markdown(
                    "".join(f'<span class="tag">{s}</span>' for s in sorted(strong)),
                    unsafe_allow_html=True
                )
            else:
                st.info("No direct skill matches — try mirroring the JD's exact terminology.")

        with c2:
            st.markdown("### ⚠️ Missing Skills")
            if missing:
                st.markdown(
                    "".join(f'<span class="tag tag-miss">{s}</span>' for s in sorted(missing)),
                    unsafe_allow_html=True
                )
            else:
                st.success("No major skill gaps found.")

        # recommendations
        st.markdown("### 🧠 Recommendations")
        for rec in recs:
            st.markdown(f'<div class="rec-card">💡 {rec}</div>', unsafe_allow_html=True)

        # what the score means
        st.markdown("### 📊 What This Score Means")
        if score >= 75:
            st.success("🟢 Strong match. Apply with confidence and focus your cover letter on their top 2-3 requirements.")
        elif score >= 50:
            st.warning("🟡 Moderate match. Add the missing skills where you honestly can, then apply.")
        else:
            st.error("🔴 Low match. Significant language gap. Rework the resume before applying or look for better-fit roles.")

st.markdown("---")
st.markdown(
    "<center><small>AI Job Match Explainer — github.com/dakshitap/ai-job-match-explainer</small></center>",
    unsafe_allow_html=True
)
