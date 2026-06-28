# Return JSON object for us to use based on text input

import requests
import json
import os
from dotenv import load_dotenv
from pydantic import BaseModel

class FootballTeam(BaseModel):
    name: str
    location: str
    MajorTrophyCount: int
    WorldCup: int
    UEFAEuro: int
    CopaAmerica: int
    captain: str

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
            "content": "Return a JSON object with exactly these keys: name, location, MajorTrophyCount, WorldCup, UEFAEuro, CopaAmerica, captain"
        },
        {
            "role": "user",
            "content": "The Portugal National Football Team is a strong team from Europe with 1 UEFA Euro Title. They are ranked 7th in the world and is led by the legend Cristiano Ronaldo."
        },
    ],
    "response_format": {"type": "json_object"}
}

response = requests.post(url, headers=headers, json=payload)

response = (response.json()["choices"][0]["message"]["content"])

team = FootballTeam.model_validate_json(response);

print(team)

# STREAMING RESULTS
# for line in response.iter_lines():
#     if line:
#         contentMessage = line.decode("utf-8")
#         if contentMessage == "data: [DONE]":
#             break
#         if not contentMessage.startswith("data: "):
#             continue
#         contentMessage = contentMessage.replace("data: ","")
#         contentMessage = json.loads(contentMessage)
#         deltaMessage = contentMessage["choices"][0]["delta"]
#         message = deltaMessage.get("content", "")
#         if len(message) > 0:
#             print(message, end="")




