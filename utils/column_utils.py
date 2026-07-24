import re
import pandas as pd


def normalize_column_name(name) -> str:
    """
    Normalize a column name for comparison.

    Example:
        " Emp ID "       -> "emp id"
        "Employee_ID"    -> "employee id"
        "Position-ID"    -> "position id"
    """
    text = str(name).strip().lower()
    text = re.sub(r"[_\-]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def compact_column_name(name) -> str:
    """
    Make a very compact version of a column name.

    Example:
        "Emp ID"       -> "empid"
        "Employee_ID"  -> "employeeid"
    """
    text = normalize_column_name(name)
    return re.sub(r"[^a-z0-9]", "", text)


def _get_columns(data):
    """
    Accept either a dataframe or a row/series.
    Return its column/index names.
    """
    if hasattr(data, "columns"):
        return list(data.columns)

    if hasattr(data, "index"):
        return list(data.index)

    return []


def find_column(data, aliases, required=False):
    """
    Find the first matching column from a list of possible aliases.

    Parameters:
        data     : pandas DataFrame or pandas Series
        aliases  : list[str] or str
        required : if True, raises an error when no column is found
    """
    if isinstance(aliases, str):
        aliases = [aliases]

    columns = _get_columns(data)

    normalized_lookup = {
        normalize_column_name(col): col
        for col in columns
    }

    compact_lookup = {
        compact_column_name(col): col
        for col in columns
    }

    for alias in aliases:
        normalized_alias = normalize_column_name(alias)
        compact_alias = compact_column_name(alias)

        if normalized_alias in normalized_lookup:
            return normalized_lookup[normalized_alias]

        if compact_alias in compact_lookup:
            return compact_lookup[compact_alias]

    if required:
        raise KeyError(
            f"Required column not found. Expected one of: {aliases}. "
            f"Available columns: {columns}"
        )

    return None


def has_any_column(data, aliases) -> bool:
    """
    Return True if at least one alias exists in the dataframe/row.
    """
    return find_column(data, aliases, required=False) is not None


def is_blank(value) -> bool:
    """
    Check whether a dataframe cell value should be treated as empty.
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


def get_column_value(row, *aliases, default=""):
    """
    Get a value from a row using multiple possible column names.

    Example:
        get_column_value(row, "Primary Skill", "Primary Skills")
    """
    actual_col = find_column(row, list(aliases), required=False)

    if actual_col is None:
        return default

    value = row.get(actual_col, default)

    if is_blank(value):
        return default

    return value


def get_existing_columns(data, alias_groups):
    """
    Given many alias groups, return actual columns found in data.

    alias_groups example:
        [
            ["Primary Skill", "Primary Skills"],
            ["Secondary Skill", "Secondary Skills"]
        ]
    """
    found = []

    for aliases in alias_groups:
        actual = find_column(data, aliases, required=False)
        if actual and actual not in found:
            found.append(actual)

    return found