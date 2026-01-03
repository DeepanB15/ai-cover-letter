from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
from resume_parser import parse_resume
from cover_letter import generate_cover_letter, analyze_job_description
from pdf_generator import create_pdf
import tempfile

app = FastAPI(title="AI Cover Letter Generator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class CoverLetterRequest(BaseModel):
    cover_letter_text: str
    company_name: str
    position: str
    applicant_name: str = ""

@app.get("/")
def read_root():
    return {"message": "AI Cover Letter Generator API", "status": "running"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/parse-resume")
async def parse_resume_endpoint(resume: UploadFile = File(...)):
    """
    Step 1: Parse and extract resume text
    """
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(resume.filename)[1]) as tmp_file:
            content = await resume.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        resume_data = parse_resume(tmp_path)
        os.unlink(tmp_path)
        
        return {
            "success": True,
            "resume_text": resume_data['text'],
            "format": resume_data['format'],
            "extracted_info": resume_data.get('extracted_info', {})
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Resume parsing failed: {str(e)}")

@app.post("/analyze-jd")
async def analyze_jd_endpoint(job_description: str = Form(...)):
    """
    Step 2: Analyze job description for key skills and requirements
    """
    try:
        analysis = analyze_job_description(job_description)
        
        return {
            "success": True,
            "analysis": analysis
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"JD analysis failed: {str(e)}")

@app.post("/generate-draft")
async def generate_draft_endpoint(
    resume_text: str = Form(...),
    job_description: str = Form(...),
    company_name: str = Form(...),
    position: str = Form(...),
    jd_analysis: str = Form(None)
):
    """
    Step 3: Generate cover letter draft using LLM
    """
    try:
        resume_data = {"text": resume_text}
        
        cover_letter_text = generate_cover_letter(
            resume_data=resume_data,
            job_description=job_description,
            company_name=company_name,
            position=position,
            jd_analysis=jd_analysis
        )
        
        return {
            "success": True,
            "cover_letter": cover_letter_text
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

@app.post("/generate-pdf")
async def generate_pdf_endpoint(request: CoverLetterRequest):
    """
    Step 4: Generate PDF from edited cover letter
    """
    try:
        pdf_path = create_pdf(
            cover_letter_text=request.cover_letter_text,
            company_name=request.company_name,
            position=request.position,
            applicant_name=request.applicant_name
        )
        
        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename=f"cover_letter_{request.company_name}_{request.position}.pdf"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")