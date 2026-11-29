import streamlit as st
from pypdf import PdfReader
from app.pipeline import generate_career_kit
from app.pdf_generator import generate_ats_pdf

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="AI Career Copilot", page_icon="🚀", layout="wide")
st.title("🚀 AI Career Copilot & ATS Resume Generator")
st.caption("Paste a Job Description + upload your existing resume (or enter rough details) to get a tailored ATS resume, skill gap roadmap, mini-project ideas, and interview Q&A.")

with st.sidebar:
    st.header("📄 Resume Header Details")
    full_name = st.text_input("Full Name", value="Vaishnavi Nakka")
    contact_line = st.text_input(
        "Contact Info",
        value="Hyderabad, India | vaishnavinakka2006@gmail.com | linkedin.com/in/vaishnavi-nakka-a6b128375 | github.com/VaishnaviNakka2006",
    )

col1, col2 = st.columns(2)
with col1:
    jd_input = st.text_area("1️⃣ Target Job / Internship Description", height=260, placeholder="Paste the full JD here...")

with col2:
    uploaded_pdf = st.file_uploader("2️⃣ Upload Existing Resume PDF (Optional)", type=["pdf"])
    extracted_text = ""
    if uploaded_pdf is not None:
        reader = PdfReader(uploaded_pdf)
        extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages)
        st.success("✅ Resume PDF extracted! You can edit or add extra rough points below.")

    profile_input = st.text_area(
        "Your Skills, Projects, Education & Certifications",
        value=extracted_text,
        height=180 if uploaded_pdf else 260,
        placeholder="Write everything roughly — college/degree, skills, tools, projects, internships, certifications...",
    )

if st.button("✨ Generate Career Kit", type="primary", use_container_width=True):
    if not jd_input.strip() or not profile_input.strip():
        st.warning("Please enter both the Job Description and your profile details.")
    else:
        with st.spinner("Analyzing JD, crafting zero-hallucination ATS resume, and preparing interview kit..."):
            try:
                result = generate_career_kit(
                    job_description=jd_input,
                    user_rough_profile=profile_input,
                )
                st.session_state["career_kit"] = result.model_dump()
            except Exception as e:
                st.error(f"Error: {str(e)}")

if "career_kit" in st.session_state:
    data = st.session_state["career_kit"]
    gap = data["gap_analysis"]
    resume = data["tailored_resume"]
    coach = data["coaching_plan"]

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Target Role", gap["target_role"])
    m2.metric("ATS Match Score", f"{gap['match_score']}%")
    m3.metric("Missing Skills to Bridge", len(gap["missing_skills"]))

    tab1, tab2, tab3, tab4 = st.tabs([
        "📄 Tailored ATS Resume",
        "🎯 Skill Gaps & Learning Roadmap",
        "🛠️ Mini-Project Ideas",
        "🎤 Interview Q&A Prep",
    ])

    with tab1:
        from app.schemas import TailoredResume
        pdf_bytes = generate_ats_pdf(
            resume=TailoredResume(**resume),
            full_name=full_name,
            contact_line=contact_line,
        )
        st.download_button(
            label="⬇️ Download Clean ATS Resume (PDF)",
            data=pdf_bytes,
            file_name="Tailored_ATS_Resume.pdf",
            mime="application/pdf",
            type="primary",
        )

        st.subheader("Professional Summary")
        st.write(resume["professional_summary"])

        if resume.get("education"):
            st.subheader("Education")
            for edu in resume["education"]:
                score_txt = f" | {edu['score']}" if edu.get("score") else ""
                st.markdown(f"**{edu['degree']}** — {edu['institution']} ({edu['duration_or_year']}{score_txt})")

        st.subheader("Technical Skills")
        for cat in resume["categorized_skills"]:
            st.markdown(f"**{cat['category_name']}:** {', '.join(cat['skills'])}")

        st.subheader("Projects")
        for proj in resume["projects"]:
            st.markdown(f"**{proj['title']}** | *{' • '.join(proj['tech_stack'])}*")
            for b in proj["bullet_points"]:
                st.markdown(f"- {b}")

        if resume.get("experience"):
            st.subheader("Experience")
            for exp in resume["experience"]:
                st.markdown(f"**{exp['role']}** — {exp['organization']} ({exp['duration']})")
                for b in exp["bullet_points"]:
                    st.markdown(f"- {b}")

        if resume.get("certifications"):
            st.subheader("Certifications & Simulations")
            for cert in resume["certifications"]:
                st.markdown(f"- {cert}")

    with tab2:
        st.subheader("✅ Matching Skills & ATS Keywords")
        st.write("**Matched:** " + ", ".join(gap["matching_skills"]))
        st.write("**Target JD Keywords:** " + ", ".join(gap["ats_keywords"]))

        st.subheader("⚠️ Missing Skills & Actionable Resources")
        for item in gap["missing_skills"]:
            with st.expander(f"{item['skill_name']} ({item['importance']})", expanded=True):
                st.write(f"**Why it matters:** {item['why_it_matters']}")
                st.info(f"📚 **What & Where to Learn:** {item['learning_topic_and_resource']}")

    with tab3:
        st.subheader("🚀 Weekend Projects to Boost Your Shortlist Chances")
        for proj in coach["recommended_projects"]:
            with st.container(border=True):
                st.markdown(f"### {proj['title']}")
                st.write(f"**Problem Statement:** {proj['problem_statement']}")
                st.write(f"**Tech Stack:** {', '.join(proj['tech_stack'])}")
                st.write("**Core Features to Build:**")
                for feat in proj["core_features_to_build"]:
                    st.markdown(f"- {feat}")
                st.success(f"**Future Resume Bullet:** {proj['resume_bullet_preview']}")

    with tab4:
        st.subheader("🎤 Tailored Interview Questions & Sample Answer Outlines")
        for idx, q in enumerate(coach["interview_questions"], 1):
            with st.expander(f"Q{idx} [{q['category']}]: {q['question']}"):
                st.write(f"**What Interviewer Looks For:** {q['what_interviewer_looks_for']}")
                st.markdown(f"**Sample Answer Outline:**\n{q['sample_answer_outline']}")