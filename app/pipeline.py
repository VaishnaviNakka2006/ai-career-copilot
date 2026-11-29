import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel
from app.schemas import (
    GapAnalysisResult,
    TailoredResume,
    CareerCoachingPlan,
    FullCareerKitResponse,
)

load_dotenv()

client = genai.Client(http_options=types.HttpOptions(timeout=90000))
MODELS = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3.8-flash"]


class StageOneOutput(BaseModel):
    gap_analysis: GapAnalysisResult
    tailored_resume: TailoredResume


def _call_with_fallback(prompt: str, schema: type[BaseModel], temperature: float):
    last_error = None
    for model_name in MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=schema,
                    temperature=temperature,
                ),
            )
            return response.parsed
        except Exception as e:
            last_error = e
            err_str = str(e)
            if any(code in err_str for code in ["503", "504", "429", "UNAVAILABLE", "DEADLINE_EXCEEDED"]):
                time.sleep(1)
                continue
            raise e
    raise last_error


def generate_career_kit(job_description: str, user_rough_profile: str) -> FullCareerKitResponse:
    # --- CALL 1: Gap Analysis + Zero-Hallucination ATS Resume ---
    stage_one_prompt = f"""
    You are an expert Technical Recruiter and ATS Resume Architect.
    Analyze the Job Description (JD) and the User's Rough Profile below.

    JOB DESCRIPTION:
    {job_description}

    USER ROUGH PROFILE (Skills, Projects, Experience):
    {user_rough_profile}

    INSTRUCTIONS:
    1. Gap Analysis:
       - Extract must-have/nice-to-have skills and exact ATS keywords from the JD.
       - Calculate `current_match_score` (0-100) strictly based on existing profile overlap.
       - Calculate `projected_match_score` (0-100, typically 88-96) assuming the candidate completes the missing skills and recommended projects.
       - For each missing skill, provide:
         * `easiest_learning_path`: Fastest 1-3 day hands-on way to master the core basics.
         * `recommended_certification`: Best free, fast, credible micro-certificate (prioritize Kaggle Learn, Forage Job Simulations, freeCodeCamp, or Google Cloud Skills Boost).
         * `direct_learning_url`: A clean, valid HTTPS URL to the official learning page (e.g., https://www.kaggle.com/learn, https://www.theforage.com, https://www.freecodecamp.org/learn, or official docs).
    2. Tailored Resume:
       - Map equivalent foundational concepts in the user's profile to exact JD terminology (e.g., 'data preprocessing' -> 'Exploratory Data Analysis (EDA) & Feature Engineering') to maximize honest ATS keyword match.
       - Rewrite projects and experience into high-impact ATS bullet points starting with strong action verbs.
    3. STRICT ZERO-HALLUCINATION RULE: Do NOT invent fake metrics, fake tools, or fake projects that the user didn't mention. Put missing skills ONLY in the missing_skills section, never in the resume.
    """

    stage_one_data: StageOneOutput = _call_with_fallback(
        prompt=stage_one_prompt,
        schema=StageOneOutput,
        temperature=0.2,
    )

    # --- CALL 2: Plug-and-Play Starter Projects & Tailored Interview Coach ---
    stage_two_prompt = f"""
    You are a Senior Hiring Manager preparing a candidate to crack interviews for this role.

    TARGET ROLE: {stage_one_data.gap_analysis.target_role}
    JOB DESCRIPTION:
    {job_description}

    IDENTIFIED SKILL GAPS:
    {[gap.model_dump() for gap in stage_one_data.gap_analysis.missing_skills]}

    CANDIDATE'S TAILORED RESUME:
    {stage_one_data.tailored_resume.model_dump()}

    INSTRUCTIONS:
    1. Recommended Projects: Design 2 plug-and-play, weekend-buildable mini-projects (4-6 hours each) that directly bridge the candidate's missing skills. For each project, include:
       - `estimated_time` (e.g., "4-6 Hours (1 Weekend)")
       - `free_dataset_or_api`: Exact free dataset (e.g., Kaggle dataset name) or public API to use immediately.
       - `step_by_step_build_guide`: 4-5 chronological steps from environment setup to GitHub/cloud deployment.
       - `resume_bullet_preview`: A ready-to-paste ATS resume bullet point once built.
    2. Interview Questions: Generate 8-10 high-probability interview questions covering:
       - Technical concepts required by the JD (especially around their gap areas)
       - Deep-dive questions grilling the specific projects on their tailored resume
       - Behavioral questions tailored to the role (with STAR method outlines).
    """

    coaching_data: CareerCoachingPlan = _call_with_fallback(
        prompt=stage_two_prompt,
        schema=CareerCoachingPlan,
        temperature=0.4,
    )

    return FullCareerKitResponse(
        gap_analysis=stage_one_data.gap_analysis,
        tailored_resume=stage_one_data.tailored_resume,
        coaching_plan=coaching_data,
    )