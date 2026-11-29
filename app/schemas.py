from pydantic import BaseModel, Field
from typing import List, Optional

# 1. Job Description & Gap Analysis Schema
class SkillGap(BaseModel):
    skill_name: str
    importance: str = Field(description="Must-Have or Nice-to-Have")
    why_it_matters: str = Field(description="How this skill is used in the target role")
    easiest_learning_path: str = Field(description="Fastest 1-3 day hands-on way to learn this skill")
    recommended_certification: str = Field(description="Best free/fast certificate name (e.g., Kaggle Learn, Forage Simulation, Google Cloud Skills Boost)")
    direct_learning_url: str = Field(description="Direct valid URL to the platform/course (e.g., https://www.kaggle.com/learn/pandas or https://www.theforage.com)")

class GapAnalysisResult(BaseModel):
    target_role: str
    current_match_score: int = Field(description="0 to 100 realistic match score based strictly on current profile")
    projected_match_score: int = Field(description="0 to 100 expected score after adding the recommended mini-projects and certifications")
    matching_skills: List[str]
    ats_keywords: List[str] = Field(description="Exact high-priority keywords from the JD")
    missing_skills: List[SkillGap]



# 2. ATS-Tailored Resume Schema
class ProjectEntry(BaseModel):
    title: str
    tech_stack: List[str]
    bullet_points: List[str] = Field(description="2-3 high-impact ATS bullet points starting with strong action verbs")

class ExperienceEntry(BaseModel):
    role: str
    organization: str
    duration: str
    bullet_points: List[str]

class SkillCategory(BaseModel):
    category_name: str = Field(description="e.g., Languages, Frameworks & Libraries, Tools & Databases")
    skills: List[str]

class EducationEntry(BaseModel):
    degree: str = Field(description="e.g., B.Tech in Computer Science & Engineering (AI & Data Science)")
    institution: str = Field(description="College or University name")
    duration_or_year: str = Field(description="e.g., 2023 - 2027 or Expected 2027")
    score: Optional[str] = Field(default=None, description="CGPA or Percentage if mentioned by user")

class TailoredResume(BaseModel):
    professional_summary: str = Field(description="2-3 line summary tailored strictly to the target JD")
    education: Optional[List[EducationEntry]] = []
    categorized_skills: List[SkillCategory]
    projects: List[ProjectEntry]
    experience: Optional[List[ExperienceEntry]] = []
    certifications: Optional[List[str]] = Field(default=[], description="Relevant certifications or job simulations mentioned by user")

# 3. Upskilling Mini-Projects & Interview Prep Schema
class RecommendedProject(BaseModel):
    title: str
    estimated_time: str = Field(description="e.g., 4-6 Hours (1 Weekend)")
    problem_statement: str
    tech_stack: List[str]
    free_dataset_or_api: str = Field(description="Exact free dataset or public API to use so user can start immediately")
    step_by_step_build_guide: List[str] = Field(description="4-5 chronological build steps from setup to GitHub deployment")
    resume_bullet_preview: str = Field(description="ATS-ready bullet point to add to resume once built")

class InterviewQuestion(BaseModel):
    category: str = Field(description="Technical, Project Deep-Dive, or Behavioral")
    question: str
    what_interviewer_looks_for: str
    sample_answer_outline: str = Field(description="Structured answer or STAR method outline")

class CareerCoachingPlan(BaseModel):
    recommended_projects: List[RecommendedProject] = Field(description="1-2 weekend projects to bridge missing skills")
    interview_questions: List[InterviewQuestion] = Field(description="8-10 tailored interview questions")

# Final Combined Output
class FullCareerKitResponse(BaseModel):
    gap_analysis: GapAnalysisResult
    tailored_resume: TailoredResume
    coaching_plan: CareerCoachingPlan