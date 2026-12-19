import os
from groq import Groq

def investigate(login, reasons, history):
    prompt = (f"Login: {login}\nRisk reasons: {reasons}\nHistory: {history}\n"
              "Explain the risk in 2 short sentences. Use only these facts.")
    try:
        reply = Groq(api_key=os.getenv("GROQ_API_KEY")).chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{"role": "user", "content": prompt}])
        return reply.choices[0].message.content
    except Exception as error:
        return f"AI explanation unavailable: {error}"