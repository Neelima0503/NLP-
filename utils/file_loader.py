import pandas as pd


def load_excel(file):
    df = pd.read_excel(file)
    df.columns = df.columns.str.strip()
    return df


def get_column_value(row, *possible_names, default=""):
    """
    Try multiple possible column names and return the first match found.
    Comparison is case-insensitive and whitespace-stripped.
    """
    row_keys_lower = {str(k).strip().lower(): k for k in row.index}
    for name in possible_names:
        normalized = str(name).strip().lower()
        if normalized in row_keys_lower:
            val = row[row_keys_lower[normalized]]
            if pd.notna(val) and str(val).strip():
                return val
    return default
