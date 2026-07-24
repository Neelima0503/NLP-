import pandas as pd


def load_excel(file, sheet_name=0):
    """
    Load an Excel file and clean column names.

    Parameters:
        file       : Streamlit uploaded file object
        sheet_name : Excel sheet name or index

    Returns:
        pandas DataFrame
    """
    df = pd.read_excel(file, sheet_name=sheet_name)

    # Strip spaces from column names
    df.columns = [str(col).strip() for col in df.columns]

    # Remove fully empty rows
    df = df.dropna(how="all")

    # Remove fully empty columns
    df = df.dropna(axis=1, how="all")

    return df