import requests
import os

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL = "mistral:7b-instruct-q4_0"

def analyze_job_description(job_description: str) -> dict:
    """
    Analyze job description to extract key skills and requirements
    """
    prompt = f"""Analyze this job description and extract:
1. Key technical skills required
2. Soft skills mentioned
3. Main responsibilities
4. Required experience level
5. Company culture indicators

Job Description:
{job_description}

Provide the analysis in a structured format."""

    try:
        response = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            },
            timeout=300
        )
        
        response.raise_for_status()
        result = response.json()
        analysis_text = result.get("response", "")
        
        return {
            "full_analysis": analysis_text,
            "summary": analysis_text[:500] + "..." if len(analysis_text) > 500 else analysis_text
        }
    
    except requests.exceptions.RequestException as e:
        return {
            "full_analysis": "Analysis unavailable",
            "summary": f"Could not analyze JD: {str(e)}"
        }

def generate_cover_letter(
    resume_data: dict,
    job_description: str,
    company_name: str,
    position: str,
    jd_analysis: str = None
) -> str:
    """
    Generate cover letter using Mistral via Ollama
    """
    
    analysis_context = ""
    if jd_analysis:
        analysis_context = f"\n\nJob Description Analysis:\n{jd_analysis}\n"
    
    prompt = f"""You are an expert cover letter writer. Based on the resume and job description provided, write a compelling, professional cover letter.

Resume Content:
{resume_data['text'][:3000]}

{analysis_context}

Job Description:
{job_description[:2000]}

Company: {company_name}
Position: {position}

Requirements for the cover letter:
1. Professional business letter format
2. Strong opening that captures attention
3. 2-3 body paragraphs highlighting:
   - Relevant experience and achievements from the resume
   - Specific skills matching the job requirements
   - Enthusiasm for the role and company
4. Clear closing with call to action
5. Professional tone throughout  
6. Length: 200-250 words 
7. DO NOT include placeholder text like [Your Name] or [Date] - write the actual content

Write the complete cover letter now:"""

    try:
        response = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9
                }
            },
            timeout=600
        )
        
        response.raise_for_status()
        result = response.json()
        cover_letter = result.get("response", "")
        
        return cover_letter.strip()
    
    except requests.exceptions.RequestException as e:
        raise Exception(f"Error connecting to Ollama: {str(e)}")