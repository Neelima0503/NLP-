import re
import pandas as pd

from utils.column_utils import find_column


def normalize_id_value(value) -> str:
    """
    Normalize Excel IDs.

    Excel sometimes converts IDs like:
        1001   -> 1001.0
        "1001" -> "1001 "

    This function converts them into clean strings.
    """
    if value is None:
        return ""

    try:
        if pd.isna(value):
            return ""
    except Exception:
        pass

    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    text = str(value).strip()

    # Convert "1001.0" to "1001"
    if re.fullmatch(r"\d+\.0", text):
        return text[:-2]

    return text


def normalize_id_column(df, aliases):
    """
    Normalize an ID column in a dataframe in-place.
    Returns the dataframe.
    """
    actual_col = find_column(df, aliases, required=False)

    if actual_col:
        df[actual_col] = df[actual_col].apply(normalize_id_value)

    return df


def normalized_id_series(df, aliases):
    """
    Return a normalized ID series from a dataframe.
    """
    actual_col = find_column(df, aliases, required=True)
    return df[actual_col].apply(normalize_id_value)