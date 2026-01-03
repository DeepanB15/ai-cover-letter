import streamlit as st
import requests
import os
from dotenv import load_dotenv  # ← ADD THIS

# Load environment variables from .env file
load_dotenv()  # ← ADD THIS

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


st.set_page_config(
    page_title="AI Cover Letter Generator",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'resume_text' not in st.session_state:
    st.session_state.resume_text = ""
if 'jd_analysis' not in st.session_state:
    st.session_state.jd_analysis = ""
if 'cover_letter_draft' not in st.session_state:
    st.session_state.cover_letter_draft = ""
if 'applicant_name' not in st.session_state:
    st.session_state.applicant_name = ""

# Helper function to make API calls
def api_call(endpoint, method="POST", files=None, data=None, json=None):
    try:
        url = f"{BACKEND_URL}/{endpoint}"
        if method == "POST":
            response = requests.post(url, files=files, data=data, json=json, timeout=600)
        else:
            response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {str(e)}")
        return None

# Sidebar
with st.sidebar:
    st.header("📋 Workflow Steps")
    
    steps = [
        "1️⃣ Upload Resume",
        "2️⃣ Analyze Job Description",
        "3️⃣ Generate Draft",
        "4️⃣ Edit & Review",
        "5️⃣ Generate PDF"
    ]
    
    for i, step_name in enumerate(steps, 1):
        if i == st.session_state.step:
            st.markdown(f"**→ {step_name}**")
        elif i < st.session_state.step:
            st.markdown(f"✅ {step_name}")
        else:
            st.markdown(f"⚪ {step_name}")
    
    st.divider()
    
    # Health check
    try:
        response = api_call("health", method="GET")
        if response and response.status_code == 200:
            st.success("✅ Backend Online")
        else:
            st.error("❌ Backend Issue")
    except:
        st.error("❌ Backend Offline")
    
    st.divider()
    if st.button("🔄 Start Over", use_container_width=True):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# Main content
st.title("📝 AI Cover Letter Generator")
st.markdown("Generate personalized cover letters powered by Mistral AI")

# Progress bar
progress = (st.session_state.step - 1) / 4
st.progress(progress)

st.divider()

# STEP 1: Upload Resume
if st.session_state.step == 1:
    st.header("Step 1: Upload Your Resume")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        resume_file = st.file_uploader(
            "Upload your resume (PDF or DOCX)",
            type=["pdf", "docx"],
            help="Upload your resume to extract your experience and skills"
        )
    
    with col2:
        st.info("💡 **Tip**: Use a well-formatted resume for best results")
    
    if resume_file:
        if st.button("📤 Parse Resume", type="primary", use_container_width=True):
            with st.spinner("Extracting resume text..."):
                files = {"resume": (resume_file.name, resume_file.getvalue(), resume_file.type)}
                response = api_call("parse-resume", files=files)
                
                if response and response.status_code == 200:
                    result = response.json()
                    st.session_state.resume_text = result['resume_text']
                    
                    # Extract name if available
                    extracted_info = result.get('extracted_info', {})
                    if extracted_info.get('name'):
                        st.session_state.applicant_name = extracted_info['name']
                    
                    st.success(f"✅ Resume parsed successfully ({result['format']} format)")
                    
                    # Show preview
                    with st.expander("📄 Preview Resume Text"):
                        st.text_area("Resume Content", st.session_state.resume_text, height=300, disabled=True)
                    
                    st.session_state.step = 2
                    st.rerun()

# STEP 2: Analyze Job Description
elif st.session_state.step == 2:
    st.header("Step 2: Enter Job Details")
    
    col1, col2 = st.columns(2)
    
    with col1:
        company_name = st.text_input("Company Name*", placeholder="e.g., Google")
    
    with col2:
        position = st.text_input("Position*", placeholder="e.g., Senior Software Engineer")
    
    job_description = st.text_area(
        "Job Description*",
        height=250,
        placeholder="Paste the complete job description here..."
    )
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 1
            st.rerun()
    
    with col3:
        if st.button("🔍 Analyze JD", type="primary", use_container_width=True, disabled=not (company_name and position and job_description)):
            with st.spinner("Analyzing job description..."):
                data = {"job_description": job_description}
                response = api_call("analyze-jd", data=data)
                
                if response and response.status_code == 200:
                    result = response.json()
                    st.session_state.jd_analysis = result['analysis']['full_analysis']
                    st.session_state.company_name = company_name
                    st.session_state.position = position
                    st.session_state.job_description = job_description
                    
                    st.success("✅ Job description analyzed!")
                    
                    with st.expander("📊 JD Analysis Results"):
                        st.write(result['analysis']['full_analysis'])
                    
                    st.session_state.step = 3
                    st.rerun()

# STEP 3: Generate Draft
elif st.session_state.step == 3:
    st.header("Step 3: Generate Cover Letter Draft")
    
    st.info(f"**Position:** {st.session_state.position} at **{st.session_state.company_name}**")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        with st.expander("📄 Your Resume (Preview)"):
            st.text_area("", st.session_state.resume_text[:1000] + "...", height=200, disabled=True)
    
    with col2:
        with st.expander("📋 Job Description (Preview)"):
            st.text_area("", st.session_state.job_description[:1000] + "...", height=200, disabled=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("⬅️ Back", use_container_width=True):
            st.session_state.step = 2
            st.rerun()
    
    with col3:
        if st.button("✨ Generate Draft", type="primary", use_container_width=True):
            with st.spinner("Generating cover letter... This may take 30-60 seconds ⏳"):
                data = {
                    "resume_text": st.session_state.resume_text,
                    "job_description": st.session_state.job_description,
                    "company_name": st.session_state.company_name,
                    "position": st.session_state.position,
                    "jd_analysis": st.session_state.jd_analysis
                }
                
                response = api_call("generate-draft", data=data)
                
                if response and response.status_code == 200:
                    result = response.json()
                    st.session_state.cover_letter_draft = result['cover_letter']
                    st.success("✅ Draft generated successfully!")
                    st.session_state.step = 4
                    st.rerun()

# STEP 4: Edit & Review
elif st.session_state.step == 4:
    st.header("Step 4: Review & Edit Your Cover Letter")
    
    st.info(f"**Position:** {st.session_state.position} at **{st.session_state.company_name}**")
    
    # Editable text area
    edited_cover_letter = st.text_area(
        "Edit your cover letter below:",
        value=st.session_state.cover_letter_draft,
        height=400,
        help="Make any changes you'd like to the generated cover letter"
    )
    
    # Character count
    word_count = len(edited_cover_letter.split())
    char_count = len(edited_cover_letter)
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Words", word_count)
    with col2:
        st.metric("Characters", char_count)
    with col3:
        st.metric("Target", "300-400 words")
    
    # Name input
    applicant_name = st.text_input(
        "Your Full Name (optional)",
        value=st.session_state.applicant_name,
        help="This will appear on the PDF"
    )
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("⬅️ Regenerate", use_container_width=True):
            st.session_state.step = 3
            st.rerun()
    
    with col2:
        if st.button("💾 Save Draft", use_container_width=True):
            st.session_state.cover_letter_draft = edited_cover_letter
            st.session_state.applicant_name = applicant_name
            st.success("✅ Draft saved!")
            
    
    with col3:
        if st.button("📄 Generate PDF", type="primary", use_container_width=True):
            st.session_state.cover_letter_draft = edited_cover_letter
            st.session_state.applicant_name = applicant_name
            st.session_state.step = 5
            st.rerun()
    

# STEP 5: Generate PDF
elif st.session_state.step == 5:
    st.header("Step 5: Download Your Cover Letter")
    
    st.success("🎉 Your cover letter is ready!")
    
    with st.spinner("Generating PDF..."):
        json_data = {
            "cover_letter_text": st.session_state.cover_letter_draft,
            "company_name": st.session_state.company_name,
            "position": st.session_state.position,
            "applicant_name": st.session_state.applicant_name
        }
        
        response = api_call("generate-pdf", json=json_data)
        
        if response and response.status_code == 200:
            st.download_button(
                label="📥 Download Cover Letter PDF",
                data=response.content,
                file_name=f"cover_letter_{st.session_state.company_name}_{st.session_state.position}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True
            )
            
            st.divider()
            
            # Preview the final text
            with st.expander("📄 Final Cover Letter Text"):
                st.text_area("", st.session_state.cover_letter_draft, height=400, disabled=True)
            
            st.divider()
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("✏️ Edit Again", use_container_width=True):
                    st.session_state.step = 4
                    st.rerun()
            
            with col2:
                if st.button("🆕 Create New", use_container_width=True):
                    for key in list(st.session_state.keys()):
                        del st.session_state[key]
                    st.rerun()

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: #666;'>
        Made By ❤️ Deepan B
    </div>
    """,
    unsafe_allow_html=True
)