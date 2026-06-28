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
MODEL = "openai/gpt-oss-20b"

QUESTION = "Who will win WC2026?"  # TODO: feel free to change this


def ask(messages):
    payload = {
        "model": MODEL,
        "messages": messages
    }
    response = requests.post(url, headers=headers, json=payload)
    return response.json()["choices"][0]["message"]["content"]


# === A: Zero-shot, no system prompt ===
messages_a = [
    {"role": "user", "content": QUESTION}
]
result_a = ask(messages_a)
print("=== A: No system prompt ===")
print(result_a)
print()


# === B: Zero-shot WITH a system prompt ===
messages_b = [
    {"role": "system", "content": "You are seasoned sports analyst and look at more that just the overall team strength, but their recent form and motivation"},
    {"role": "user", "content": QUESTION}
]
result_b = ask(messages_b)
print("=== B: With system prompt ===")
print(result_b)
print()


# === C: Few-shot (2 example Q&A pairs before the real question) ===
messages_c = [
    {"role": "system", "content": "You are seasoned sports analyst and look at more that just the overall team strength, but their recent form and motivation"},
    {"role": "user", "content": "What team will be a dark horse at the WC2026"},
    {"role": "assistant", "content": "Not many will expect them, but Ivory Coast has been building a very strong team to compete. They have a team with many stars playing at big clubs, and they just narrowly lost to Germany in the group stages."},
    {"role": "user", "content": "What team will make an early exit in the WC2026"},
    {"role": "assistant", "content": "Taking all factors into consideration, Iran might make an early exit. Though their team is formidable, the circumstances are against them with the restrictions on travel and the conflict between the US and Iran. This will not be benefiocial to the teams performance. Another is Uruguay with the "},
    {"role": "user", "content": QUESTION}
]
result_c = ask(messages_c)
print("=== C: Few-shot ===")
print(result_c)
print()


# === D: Chain-of-thought ===
messages_d = [
    {"role": "system", "content": "You are seasoned sports analyst and look at more that just the overall team strength, but their recent form, what's going on behind the scenes and motivation. Think step by step about your answer."},
    {"role": "user", "content": QUESTION}
]
result_d = ask(messages_d)
print("=== D: Chain-of-thought ===")
print(result_d)
print()


# === FINDINGS ===
# A (no system prompt):
# TODO: what did you notice about tone/structure/length?

# B (system prompt):
# TODO: how did adding a role change the answer compared to A?

# C (few-shot):
# TODO: did the model copy the format/style of your examples?

# D (chain-of-thought):
# TODO: was the reasoning visible? did the final answer differ from A?

# Overall:
# TODO: which approach gave the most useful answer for this question, and why?