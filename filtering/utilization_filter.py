import re
import pandas as pd


def convert_percentage(value):
    if pd.isna(value):
        return 0

    value = str(value).replace("%", "").strip()

    try:
        return float(value)
    except ValueError:
        return 0


def is_month_column(column_name):
    pattern = r"^[A-Za-z]{3}'\d{2}$"
    return bool(re.match(pattern, str(column_name).strip()))


def get_latest_3_month_columns(df):
    month_cols = [col for col in df.columns if is_month_column(col)]

    if len(month_cols) < 3:
        raise ValueError("Utilization file must contain at least 3 month columns like Mar'26, Apr'26, May'26.")

    return month_cols[-3:]


def calculate_utilization_fields(df):
    df = df.copy()

    latest_3_months = get_latest_3_month_columns(df)

    for col in latest_3_months:
        df[col] = df[col].apply(convert_percentage)

    df["Last_3_Month_Avg_Utilization"] = df[latest_3_months].mean(axis=1)
    df["Latest_Month_Utilization"] = df[latest_3_months[-1]]
    df["Latest_3_Months_Used"] = ", ".join(latest_3_months)

    return df


def filter_available_resources(util_df):
    util_df = calculate_utilization_fields(util_df)

    filtered_df = util_df[
        (util_df["Resource Type"].astype(str).str.lower().str.strip() == "not dedicated")
        &
        (
            (util_df["Last_3_Month_Avg_Utilization"] < 50)
            |
            (util_df["Latest_Month_Utilization"] == 0)
        )
    ]

    return filtered_df 