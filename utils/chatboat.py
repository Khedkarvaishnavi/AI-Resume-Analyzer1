import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")

def interview_chatbot(question: str) -> str:
    prompt = f"""
You are an interview preparation coach.

Answer in this EXACT format:

TITLE:
Short heading

CONCISE_ANSWER:
2–3 lines simple definition

KEY_POINTS:
1. point
2. point
3. point

EXAMPLE:
short code or real-life example

INTERVIEW_TIP:
1 line tip

Question:
{question}
"""
    response = model.generate_content(prompt)
    return response.text