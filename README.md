# 🚀 AI Career Copilot & ATS Resume Generator

An end-to-end AI career assistant that transforms raw user profiles or existing PDF resumes into ATS-optimized resumes tailored to a target Job Description—complete with skill-gap roadmaps, weekend mini-project blueprints, and role-specific interview preparation.

## ✨ Key Features
- **Zero-Hallucination ATS Resume Tailoring:** Rewrites projects and experience into high-impact action bullets aligned with JD keywords without fabricating metrics or tools.
- **PDF Resume Extraction & Clean ATS PDF Export:** Extracts text from existing resumes (`pypdf`) and generates single-column, recruiter-ready PDFs (`fpdf2`).
- **Skill Gap & Match Scoring:** Computes an ATS match score and identifies missing must-have skills with targeted free learning resources.
- **Actionable Mini-Project Blueprints:** Suggests weekend-buildable projects (with tech stacks and resume bullet previews) to bridge missing skills.
- **Tailored Interview Prep Kit:** Generates technical, project deep-dive, and STAR-method behavioral questions based on the user's actual projects and target JD.
- **Resilient Multi-Model Pipeline:** Built with Pydantic structured outputs and automatic model fallback handling for high availability.

## 🛠️ Tech Stack
- **Frontend:** Streamlit
- **Backend & Orchestration:** Python, FastAPI, Pydantic
- **AI / LLM:** Google Gemini API (`google-genai`) with Structured JSON Schemas
- **PDF Processing:** `pypdf`, `fpdf2`

## ⚙️ Local Setup
```bash
git clone [https://github.com/VaishnaviNakka2006/ai-career-copilot.git](https://github.com/VaishnaviNakka2006/ai-career-copilot.git)
cd ai-career-copilot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt