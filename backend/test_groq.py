from groq import Groq
from app.config import GROQ_API_KEY, GROQ_MODEL

client = Groq(api_key=GROQ_API_KEY)

try:
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "user", "content": "Say hello"}
        ],
    )

    print(response.choices[0].message.content)

except Exception as error:
    print(type(error).__name__)
    print(error)