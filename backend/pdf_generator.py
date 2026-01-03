from fpdf import FPDF
import tempfile
from datetime import datetime

class CoverLetterPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=20)

def create_pdf(
    cover_letter_text: str,
    company_name: str,
    position: str,
    applicant_name: str = ""
) -> str:
    """
    Generate professional PDF from cover letter text
    """
    pdf = CoverLetterPDF()
    pdf.add_page()
    
    # Add margins
    pdf.set_margins(25, 25, 25)
    
    # Applicant name (if provided)
    if applicant_name:
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 8, txt=applicant_name, ln=True)
        pdf.ln(2)
    
    # Date
    pdf.set_font("Arial", size=11)
    pdf.cell(0, 6, txt=datetime.now().strftime("%B %d, %Y"), ln=True)
    pdf.ln(8)
    
    # Company info
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(0, 6, txt=f"Hiring Manager", ln=True)
    pdf.set_font("Arial", size=11)
    pdf.cell(0, 6, txt=company_name, ln=True)
    pdf.cell(0, 6, txt=f"Re: {position}", ln=True)
    pdf.ln(8)
    
    # Cover letter body
    pdf.set_font("Arial", size=11)
    
    # Split text into paragraphs
    paragraphs = cover_letter_text.split('\n\n')
    
    for paragraph in paragraphs:
        if paragraph.strip():
            clean_para = paragraph.strip()
            pdf.multi_cell(0, 6, txt=clean_para, align='L')
            pdf.ln(4)
    
    # Closing
    pdf.ln(6)
    pdf.cell(0, 6, txt="Sincerely,", ln=True)
    pdf.ln(10)
    if applicant_name:
        pdf.cell(0, 6, txt=applicant_name, ln=True)
    
    # Save to temp file
    tmp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf",
        prefix=f"cover_letter_{company_name.replace(' ', '_')}_"
    )
    pdf.output(tmp_file.name)
    
    return tmp_file.name