import requests
import os
from dotenv import load_dotenv
import httpx
import asyncio
import time

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/chat/completions"

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {groq_api_key}"
}

MODEL = "openai/gpt-oss-20b"


async def ask_async(question):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": question}
        ]
    }
    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, json=payload)
        return response.json()["choices"][0]["message"]["content"]

async def heartbeat():
    while True:
        print("...waiting for answer...")
        await asyncio.sleep(0.1)

async def main():
    start = time.time()

    heartbeat_task = asyncio.create_task(heartbeat())

    results = await asyncio.gather(
        ask_async("What country has the best chance to win WC2026?"),
        ask_async("What club the best chance to win the Champions League?")
    )

    heartbeat_task.cancel()  # stop the heartbeat once both answers are in

    end = time.time()

    print("=== Result 1 ===")
    print(results[0])
    print()
    print("=== Result 2 ===")
    print(results[1])
    print()
    print(f"Total time: {end - start:.2f} seconds")


asyncio.run(main())