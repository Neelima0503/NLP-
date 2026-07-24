import re
import pandas as pd


def is_empty_text(value) -> bool:
    """
    Check whether a value is empty or meaningless.
    """
    if value is None:
        return True

    try:
        if pd.isna(value):
            return True
    except Exception:
        pass

    text = str(value).strip()

    return text == "" or text.lower() in {"nan", "none", "nat", "null"}


def clean_text(value, lowercase=False) -> str:
    """
    General text cleaner.

    Keeps characters useful for skills:
        C#
        C++
        .NET
        Node.js
        CI/CD
        Power BI
    """
    if is_empty_text(value):
        return ""

    text = str(value).strip()

    # Normalize common separators/spaces
    text = text.replace("\u00a0", " ")
    text = re.sub(r"\s+", " ", text)

    # Keep useful technical characters
    text = re.sub(r"[^A-Za-z0-9+#./&,\-()\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    if lowercase:
        text = text.lower()

    return text