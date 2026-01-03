import PyPDF2
import docx
import os
import re

def parse_resume(file_path: str) -> dict:
    """
    Parse resume from PDF or DOCX file and extract basic info
    """
    file_extension = os.path.splitext(file_path)[1].lower()
    
    if file_extension == '.pdf':
        text = parse_pdf(file_path)
    elif file_extension in ['.docx', '.doc']:
        text = parse_docx(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_extension}")
    
    # Extract basic information
    extracted_info = extract_basic_info(text)
    
    return {
        "text": text,
        "format": file_extension,
        "extracted_info": extracted_info
    }

def parse_pdf(file_path: str) -> str:
    """Extract text from PDF"""
    text = ""
    with open(file_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
    return text

def parse_docx(file_path: str) -> str:
    """Extract text from DOCX"""
    doc = docx.Document(file_path)
    text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
    return text

def extract_basic_info(text: str) -> dict:
    """
    Extract basic information like name, email, phone from resume
    """
    info = {
        "name": "",
        "email": "",
        "phone": ""
    }
    
    # Extract email
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    if emails:
        info["email"] = emails[0]
    
    # Extract phone
    phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
    phones = re.findall(phone_pattern, text)
    if phones:
        info["phone"] = ''.join(phones[0]) if isinstance(phones[0], tuple) else phones[0]
    
    # Extract name (assume first line or first capitalized words)
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if lines:
        for line in lines[:5]:
            if not re.search(email_pattern, line) and not re.search(phone_pattern, line):
                if len(line.split()) <= 4 and line[0].isupper():
                    info["name"] = line
                    break
    
    return info