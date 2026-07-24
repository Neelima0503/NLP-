import json
import os
import re
import time

from dotenv import load_dotenv

from config.settings import GROQ_MODEL, LLM_MAX_RETRIES


load_dotenv()

_llm = None


def get_llm():
    """
    Lazy-load the Groq LLM client.

    Returns:
        ChatGroq instance if GROQ_API_KEY exists
        None if key is missing or client cannot be created
    """
    global _llm

    if _llm is not None:
        return _llm

    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key:
        return None

    try:
        from langchain_groq import ChatGroq

        _llm = ChatGroq(
            model=GROQ_MODEL,
            temperature=0,
            api_key=api_key,
        )
        return _llm

    except Exception:
        _llm = None
        return None


def is_llm_available() -> bool:
    """
    Return True if Groq LLM is configured and loadable.
    """
    return get_llm() is not None


def extract_json_from_text(text):
    """
    Extract JSON object/array from an LLM response.

    Handles responses like:
        ```json
        [...]
        ```
    """
    if text is None:
        raise ValueError("Empty LLM response")

    text = str(text).strip()

    text = re.sub(r"^```(?:json)?", "", text).strip()
    text = re.sub(r"```$", "", text).strip()

    if text.startswith("[") or text.startswith("{"):
        return json.loads(text)

    match = re.search(r"(\[.*\]|\{.*\})", text, re.DOTALL)

    if not match:
        raise ValueError(f"No JSON found in LLM response: {text[:200]}")

    return json.loads(match.group(0))


def call_llm_json(prompt, expected_type=None, expected_len=None):
    """
    Call LLM and parse JSON safely.

    Parameters:
        prompt        : LLM prompt
        expected_type : list or dict
        expected_len  : required length for list output

    Returns:
        parsed JSON object/list or None
    """
    llm = get_llm()

    if llm is None:
        return None

    for attempt in range(LLM_MAX_RETRIES + 1):
        try:
            response = llm.invoke(prompt)
            parsed = extract_json_from_text(response.content)

            if expected_type is not None and not isinstance(parsed, expected_type):
                raise ValueError(f"Expected {expected_type}, got {type(parsed)}")

            if expected_len is not None and hasattr(parsed, "__len__"):
                if len(parsed) != expected_len:
                    raise ValueError(
                        f"Expected length {expected_len}, got {len(parsed)}"
                    )

            return parsed

        except Exception:
            time.sleep(0.5 * (attempt + 1))

    return None