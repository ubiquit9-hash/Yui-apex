import httpx
from app.config import HF_TOKEN, HF_MODEL, HF_BASE_URL, MAX_OUTPUT_TOKENS, YUI_SYSTEM_PROMPT

class ModelNotConfigured(Exception):
    pass

class ModelProviderError(Exception):
    pass

async def generate_reply(history: list[dict], user_message: str) -> str:
    if not HF_TOKEN:
        raise ModelNotConfigured("HF_TOKEN is not configured in the server environment.")
    if not HF_MODEL:
        raise ModelNotConfigured("HF_MODEL is not configured.")

    messages = [{"role": "system", "content": YUI_SYSTEM_PROMPT}, *history,
                {"role": "user", "content": user_message}]
    headers = {"Authorization": f"Bearer {HF_TOKEN}", "Content-Type": "application/json"}
    payload = {
        "model": HF_MODEL, "messages": messages,
        "max_tokens": MAX_OUTPUT_TOKENS, "temperature": 0.4, "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(90.0, connect=15.0)) as client:
            response = await client.post(HF_BASE_URL, headers=headers, json=payload)
    except httpx.TimeoutException as exc:
        raise ModelProviderError("Model provider timed out. Retry later.") from exc
    except httpx.HTTPError as exc:
        raise ModelProviderError("Could not reach the model provider.") from exc

    if response.status_code in (401, 403):
        raise ModelProviderError("Provider rejected the token or its permissions.")
    if response.status_code == 429:
        raise ModelProviderError("Provider rate limit or quota reached.")
    if response.status_code >= 500:
        raise ModelProviderError("Model provider is temporarily unavailable.")
    if response.is_error:
        raise ModelProviderError(f"Provider returned HTTP {response.status_code}.")

    try:
        content = response.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise ModelProviderError("Provider returned an unexpected response format.") from exc
    if not isinstance(content, str) or not content.strip():
        raise ModelProviderError("Provider returned an empty response.")
    return content.strip()
