import streamlit as st
import PyPDF2
import io
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load API key
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)

# Streamlit UI
st.set_page_config(page_title="AI Resume Critiquer", page_icon="📄", layout="centered")
st.title("AI Resume Critiquer")
st.markdown("Upload your resume and get instant feedback!")

# Debug: Show available models
#st.write("🔍 Available Gemini models you can use:")
#for m in genai.list_models():
 #   if "generateContent" in m.supported_generation_methods:
  #      st.write(m.name)

# Upload + role input
uploaded_file = st.file_uploader("Upload your resume (PDF or TXT)", type=["pdf", "txt"])
job_role = st.text_input("Enter the job role you are targeting (optional)")
analyze = st.button("Analyze Resume")

# Function to extract PDF text
def extract_text_from_pdf(pdf_file):
    pdf_reader = PyPDF2.PdfReader(pdf_file)
    text = ""
    for page in pdf_reader.pages:
        if page.extract_text():
            text += page.extract_text() + "\n"
    return text

# Function to extract text from uploaded file
def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        return extract_text_from_pdf(io.BytesIO(uploaded_file.read()))
    return uploaded_file.read().decode("utf-8")

# Main logic
if analyze and uploaded_file:
    try:
        file_content = extract_text_from_file(uploaded_file)

        # Debug: show extracted text preview
        st.write("📄 Extracted resume text (first 500 chars):")
        st.code(file_content[:500])

        if not file_content.strip():
            st.error("❌ No readable text found in the uploaded file. Try another PDF or TXT.")
            st.stop()

        # Build prompt
        system_prompt = "You are an expert resume reviewer with years of experience in HR and recruitment."
        user_prompt = f"""
        Please analyze this resume and provide constructive feedback.
        Focus on:
        1. Content clarity and impact
        2. Skills presentation
        3. Experience descriptions
        4. Improvements for {job_role if job_role else 'general job applications'}

        Resume content:
        {file_content}
        """
        full_prompt = f"{system_prompt}\n\n{user_prompt}"

        # ✅ Use one of the listed models (adjust this after you see st.write output above)
        model = genai.GenerativeModel("models/gemini-2.0-flash")

        response = model.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=1000,
            )
        )

        # Debug: raw response
        st.write("🔍 Raw Gemini response:")
        st.write(response)

        # Display analysis if text exists
        if response and response.text:
            st.markdown("### 📋 Analysis Result")
            st.markdown(response.text)
        else:
            st.error("⚠️ No response text received. Check model name or PDF content.")

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
st.markdown(
    """
    <style>
    .stApp {
        background-image: url("https://images.unsplash.com/photo-1507525428034-b723cf961d3e");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }
    </style>
    """,
    unsafe_allow_html=True
)