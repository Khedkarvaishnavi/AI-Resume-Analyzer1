import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-2.5-flash")

def hr_executive_analysis(resume_text, jd_text, ats_score):
    prompt = f"""
You are a senior HR executive reviewing resumes.

STRICT RULES:
- Do NOT use emojis, symbols, or icons.
- Do NOT write paragraphs.
- Each point must be ONE line only.
- Max 10–12 words per point.
- First 2–3 words of EVERY point MUST be bold using *text*.
- Do NOT combine ideas using commas.
- Use professional HR language only.
- Content MUST be derived from the given resume and job description.

ATS Score: {ats_score}%

Job Description:
{jd_text}

Resume:
{resume_text}

OUTPUT FORMAT (FOLLOW EXACTLY):

Executive Summary:
- *[Profile Level]:* ...
- *[Experience Type]:* ...
- *[Career Focus]:* ...

Key Strengths:
- *[Strength Area]:* ...
- *[Strength Area]:* ...
- *[Strength Area]:* ...

Areas for Improvement:
- *[Improvement Area]:* ...
- *[Improvement Area]:* ...

Hiring Recommendation:
- *[Recommendation]:* ...
"""
    response = model.generate_content(prompt)
    return response.text.strip()