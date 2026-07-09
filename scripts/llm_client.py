
import os
import requests
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv()

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
NVIDIA_URL = "https://integrate.api.nvidia.com/v1/chat/completions"


def _provider():
    if os.getenv("OPENROUTER_API_KEY"):
        return "openrouter"
    if os.getenv("NVIDIA_API_KEY"):
        return "nvidia"
    raise RuntimeError(
        "Set OPENROUTER_API_KEY or NVIDIA_API_KEY in your .env before running any agent script."
    )


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=20))
def chat(messages, temperature=0.4, max_tokens=1500):
    """
    messages: list of {"role": "system"|"user"|"assistant", "content": str}
    returns: str (assistant reply text)
    """
    provider = _provider()

    if provider == "openrouter":
        url = OPENROUTER_URL
        headers = {
            "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://crowdwisdomtrading.com",
            "X-Title": "CWT Marketing Hermes Agents",
        }
        model = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.1-70b-instruct")
    else:
        url = NVIDIA_URL
        headers = {
            "Authorization": f"Bearer {os.environ['NVIDIA_API_KEY']}",
            "Content-Type": "application/json",
        }
        model = os.getenv("NVIDIA_MODEL", "meta/llama-3.1-70b-instruct")

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=90)
    resp.raise_for_status()
    data = resp.json()
    return data["choices"][0]["message"]["content"]


def ask(system_prompt: str, user_prompt: str, **kw) -> str:
    return chat(
        [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        **kw,
    )
