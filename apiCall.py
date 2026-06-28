import requests
import os
from dotenv import load_dotenv

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/chat/completions"

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {groq_api_key}"
}

payload = {
    "model": "openai/gpt-oss-20b",
    "messages":[
        {
            "role": "system",
            "content": "You are a football analyst that knows about the details of the game rather than just hype. Be concise and opinionated."
        },
        {
            "role": "user",
            "content": "WC2026 favorite team to win"
        }
    ]
}

response = requests.post(url, headers=headers, json=payload)

print(response.status_code)
print(response.json())
print(response.json()["choices"][0]["message"]["content"])