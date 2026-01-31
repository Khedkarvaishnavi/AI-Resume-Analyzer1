import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")


def student_resume_analysis(resume, jd):
    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = f"""
    You are an experienced HR interviewer.

    Give output in this EXACT format:

    SKILLS_PRESENT:
    - point
    - point

    MISSING_SKILLS:
    - point
    - point

    STRENGTHS:
    - point
    - point

    WEAKNESSES:
    - point
    - point

    COURSE_RECOMMENDATIONS:
    - point
    - point

    10 QUESTION RELATED JOB POSITION
    
    Resume:
    {resume}

    Job Description:
    {jd}
    """
    return model.generate_content(prompt).text
