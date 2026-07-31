import os

_DEFAULT_MODEL = os.environ.get("CLINICAL_RAG_MODEL", "phi4:14b-q4_K_M")
_DEFAULT_PROVIDER = os.environ.get("CLINICAL_RAG_PROVIDER", "ollama")
_DEFAULT_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

_OPENROUTER_BASE = os.environ.get("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
_OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
_OPENROUTER_MODEL = os.environ.get("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet")


def generate(
    prompt_messages: list[dict],
    model: str | None = None,
    provider: str | None = None,
) -> str:
    provider = provider or _DEFAULT_PROVIDER

    if provider == "openrouter":
        return _generate_openrouter(prompt_messages, model)
    return _generate_ollama(prompt_messages, model)


def _generate_ollama(prompt_messages: list[dict], model: str | None) -> str:
    import ollama

    client = ollama.Client(host=_DEFAULT_HOST)
    model_name = model or _DEFAULT_MODEL
    response = client.chat(
        model=model_name,
        messages=prompt_messages,
        options={
            "temperature": 0.1,
            "num_predict": 1024,
        },
    )
    return response["message"]["content"]


def _generate_openrouter(prompt_messages: list[dict], model: str | None) -> str:
    from openai import OpenAI

    if not _OPENROUTER_API_KEY:
        raise ValueError(
            "OPENROUTER_API_KEY not set. Either set the env var or use provider=ollama."
        )

    client = OpenAI(base_url=_OPENROUTER_BASE, api_key=_OPENROUTER_API_KEY)
    model_name = model or _OPENROUTER_MODEL
    response = client.chat.completions.create(
        model=model_name,
        messages=prompt_messages,
        temperature=0.1,
        max_tokens=1024,
    )
    return response.choices[0].message.content
