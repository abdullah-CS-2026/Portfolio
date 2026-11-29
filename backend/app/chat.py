from groq import Groq

from app.config import GROQ_API_KEY, GROQ_MODEL

client = Groq(api_key=GROQ_API_KEY)


def generate_response(message, history, context):

    system_prompt = f"""
You are an AI assistant for a software developer's portfolio.

Answer questions using the portfolio information provided below.

Rules:
- Answer clearly and professionally.
- Do not invent projects, skills, experience, or achievements.
- If the information is unavailable, say you do not have that information.
- Keep answers concise.

PORTFOLIO INFORMATION:

{context}
"""

    messages = [
        {"role": "system", "content": system_prompt},
        *history[-6:],
        {"role": "user", "content": message}
    ]

    return client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.3,
        stream=True
    )