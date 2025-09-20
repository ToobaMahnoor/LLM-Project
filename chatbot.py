# chatbot.py

import requests

API_KEY = "sk-0ab16bc5566247ae9cc49116f1b04e3f"  # TUM chatbot key
BASE_URL = "https://chatbot.ccbe.ed.tum.de"

def ask_llm(prompt):
    url = f"{BASE_URL}/api/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "openai/gpt-4o",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": 1000
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"]

    except Exception as e:
        print("❌ LLM API call failed:", e)
        return "⚠️ Report generation failed due to LLM error."
