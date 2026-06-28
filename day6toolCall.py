import requests
import os
from dotenv import load_dotenv
import httpx
import asyncio
import time
import json

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/chat/completions"

search_url = "https://api.search.brave.com/res/v1/web/search"

last_search_api = 0.0
BRAVE_MIN_INTERVAL = 1.1

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {groq_api_key}"
}

MODEL = "openai/gpt-oss-20b"

def sum_calculator(x, y):
    result = x+y
    return json.dumps({"result": result})

def weather_check(city):
    return "32"

async def web_search(query):
    global last_search_api
    elapsed_time = time.time() - last_search_api
    if elapsed_time < BRAVE_MIN_INTERVAL:
        await asyncio.sleep(BRAVE_MIN_INTERVAL - elapsed_time)

    brave_search_api_key = os.getenv("BRAVE_SEARCH_API_KEY")
    search_url = "https://api.search.brave.com/res/v1/web/search"
    headers = {
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "X-Subscription-Token": brave_search_api_key,
    }
    params = {
        "q": query
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(search_url, headers=headers, params=params)
        results = response.json()
        results = results["web"]["results"][0]
        last_search_api = time.time()
        return json.dumps(results)

summation_tool = {
                    "type": "function",
                    "function": {
                        "name": "summation",
                        "description": "Evaluate a 2 variable summation expression",
                        "parameters": {
                        "type": "object",
                        "properties": {
                            "x": {
                            "type": "integer",
                            "description": "The first variable of the summation"
                            },
                            "y": {
                            "type": "integer",
                            "description": "The second variable of the summation"
                            },
                        },
                        "required": ["x", "y"]
                        }
                    }
                }

web_search_tool = {
                    "type": "function",
                    "function": {
                        "name": "web_search",
                        "description": "Search for results on the web, return results with title, description, and links",
                        "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                            "type": "string",
                            "description": "The query to do the web search"
                            },
                        },
                        "required": ["query"]
                        }
                    }
                }

ALL_TOOLS = [summation_tool, web_search_tool]

tool_mapping = {
    "summation": sum_calculator,
    "web_search": web_search
}



async def ask_async(messages):
    
    async with httpx.AsyncClient() as client:
        while True:
            payload = {
                "model": MODEL,
                "messages": messages,
                "tools": ALL_TOOLS,
            }

            response = await client.post(url, headers=headers, json=payload)
            message = response.json()["choices"][0]["message"]

            # Wants tool call
            if message.get("tool_calls"):
                messages.append(message)

                for tool_call in message["tool_calls"]:
                    function_name = tool_call["function"]["name"]
                    arguments = json.loads(tool_call["function"]["arguments"])
                    print(f"DEBUG: model called {function_name} with {arguments}")  # add this

                    function_to_call = tool_mapping[function_name]
                    if function_to_call == web_search:
                        result = await function_to_call(**arguments)
                    else:
                        result = function_to_call(**arguments)

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": result
                    })

                continue

            else:
                return message["content"]


async def heartbeat():
    while True:
        print("...waiting for answer...")
        await asyncio.sleep(0.1)

async def main(message):
    start = time.time()

    heartbeat_task = asyncio.create_task(heartbeat())

    results = await ask_async(message)

    heartbeat_task.cancel()  # stop the heartbeat once both answers are in

    end = time.time()

    print("=== Result 1 ===")
    print(results[0])
    print()
    print(f"Total time: {end - start:.2f} seconds")

async def cli_app():
    messages = [
        {
            "role": "system",
            "content": "You are a assistant with many tools at dispose. Figure out which tool is best (if necessary) to aid you to assist the user and answer their questions. Today is June 28th, 2026. You are not up to date with your knowledge of the world, so use the web search tool to get the latest information if something date related is asked."
        }
    ]
    while True:
        question = input("Enter a question: ")
        if question.lower() == "exit":
            break
        else:
            messages.append({
                "role": "user", 
                "content": question
            })
            result = await main(messages)
            print(f"Bot: {result}")

asyncio.run(cli_app())