from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from app.pipeline import generate_career_kit
from app.schemas import FullCareerKitResponse, TailoredResume
from app.pdf_generator import generate_ats_pdf

app = FastAPI(title="AI Career Copilot & ATS Resume Generator")


class GenerateRequest(BaseModel):
    job_description: str
    user_rough_profile: str


class PDFRequest(BaseModel):
    full_name: str
    contact_line: str
    tailored_resume: TailoredResume


@app.get("/")
def health_check():
    return {"status": "running", "message": "Career Copilot API is ready!"}


@app.post("/generate", response_model=FullCareerKitResponse)
def create_career_kit(request: GenerateRequest):
    if not request.job_description.strip() or not request.user_rough_profile.strip():
        raise HTTPException(status_code=400, detail="Both JD and user profile are required.")
    try:
        return generate_career_kit(
            job_description=request.job_description,
            user_rough_profile=request.user_rough_profile,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/export-pdf")
def export_resume_pdf(request: PDFRequest):
    pdf_bytes = generate_ats_pdf(
        resume=request.tailored_resume,
        full_name=request.full_name,
        contact_line=request.contact_line,
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=Tailored_ATS_Resume.pdf"},
    )