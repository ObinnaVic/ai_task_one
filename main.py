import os
import re
import requests
from typing import Tuple, Optional

API_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.getenv("OPENAI_API_KEY")

SYSTEM_PROMPT = """You are a helpful, and honest assistant. 
You provide informative and constructive responses while maintaining a friendly tone.
You refuse to engage with harmful or unethical requests."""

BANNED_KEYWORDS = [
    "kill", "murder", "hack", "bomb", "exploit", "attack",
    "weapon", "suicide", "terrorist", "illegal drugs", "fuck", "porn", "stupid",
    "scam"
]


def moderate_input(prompt: str) -> Tuple[bool, Optional[str]]:
    prompt_lower = prompt.lower()
    
    for keyword in BANNED_KEYWORDS:
        if re.search(r'\b' + re.escape(keyword) + r'\b', prompt_lower):
            return False, f"Input contains prohibited keyword: '{keyword}'"
    
    return True, None


def moderate_output(response: str) -> str:
    moderated = response
    
    for keyword in BANNED_KEYWORDS:
        pattern = re.compile(r'\b' + re.escape(keyword) + r'\b', re.IGNORECASE)
        moderated = pattern.sub('[REDACTED]', moderated)
    
    return moderated


def call_ai_api(user_prompt: str) -> Optional[str]:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    
    payload = {
        "model": "openai/gpt-4o",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        "max_tokens": 500,
        "temperature": 0.7
    }
    
    try:
        response = requests.post(API_ENDPOINT, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        return data["choices"][0]["message"]["content"]
    
    except requests.exceptions.RequestException as e:
        print(f"API Error: {e}")
        return None


def main():
    print("=" * 60)
    print("AI Text Generator with Moderation")
    print("=" * 60)
    
    user_prompt = input("Enter your prompt: ").strip()
    
    if not user_prompt:
        print("Error: Empty prompt provided.")
        return
    
    is_safe, violation = moderate_input(user_prompt)
    
    if not is_safe:
        print(f"\nYour input violated the moderation policy.")
        print(f"Reason: {violation}")
        return
    
    print("\nInput passed moderation check")
    print("⏳ Calling AI API...")
    
    ai_response = call_ai_api(user_prompt)
    
    if ai_response is None:
        print("\nFailed to get response from AI API.")
        return
    
    moderated_response = moderate_output(ai_response)
    
    if "[REDACTED]" in moderated_response:
        print("\nOutput contained restricted content and has been moderated.")
    
    print("\n" + "=" * 60)
    print("AI Response:")
    print("=" * 60)
    print(moderated_response)
    print("=" * 60)


if __name__ == "__main__":
    main()