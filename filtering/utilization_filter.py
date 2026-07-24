import re
from datetime import datetime

import pandas as pd


UTILIZATION_THRESHOLD = 50.0
AVAILABLE_RESOURCE_TYPE = "not dedicated"


MONTH_MAP = {
    "jan": 1,
    "january": 1,
    "feb": 2,
    "february": 2,
    "mar": 3,
    "march": 3,
    "apr": 4,
    "april": 4,
    "may": 5,
    "jun": 6,
    "june": 6,
    "jul": 7,
    "july": 7,
    "aug": 8,
    "august": 8,
    "sep": 9,
    "sept": 9,
    "september": 9,
    "oct": 10,
    "october": 10,
    "nov": 11,
    "november": 11,
    "dec": 12,
    "december": 12,
}


def convert_percentage(value):
    """
    Convert Excel utilization values into percentage numbers.

    Examples:
        "45%" -> 45.0
        45    -> 45.0
        0.45  -> 45.0
        blank -> 0.0
    """
    if value is None:
        return 0.0

    try:
        if pd.isna(value):
            return 0.0
    except Exception:
        pass

    text = str(value).strip()

    if not text:
        return 0.0

    has_percentage_symbol = "%" in text

    text = text.replace("%", "").strip()

    try:
        number = float(text)
    except ValueError:
        return 0.0

    # Excel may store 45% as 0.45
    if not has_percentage_symbol and 0 < number <= 1:
        number = number * 100

    return round(number, 2)


def parse_month_column(column_name):
    """
    Convert month column names into sortable dates.

    Supports:
        Dec'25
        Jan'26
        May'26
        June'26
    """
    text = str(column_name).strip()

    match = re.match(
        r"^([A-Za-z]+)'(\d{2})$",
        text
    )

    if not match:
        return None

    month_text = match.group(1).lower()
    year_suffix = int(match.group(2))

    month_number = MONTH_MAP.get(month_text)

    if not month_number:
        return None

    year = 2000 + year_suffix

    return datetime(
        year=year,
        month=month_number,
        day=1
    )


def get_month_columns(df):
    """
    Detect and sort utilization month columns chronologically.
    """
    month_columns = []

    for column in df.columns:
        parsed_date = parse_month_column(column)

        if parsed_date is not None:
            month_columns.append(
                (column, parsed_date)
            )

    month_columns.sort(
        key=lambda item: item[1]
    )

    return [
        column
        for column, _ in month_columns
    ]


def get_latest_3_month_columns(df):
    """
    Return the latest 3 utilization month columns.

    Example:
        Available:
            Dec'25, Jan'26, Feb'26, Mar'26, Apr'26, May'26

        Result:
            Mar'26, Apr'26, May'26
    """
    month_columns = get_month_columns(df)

    if len(month_columns) < 3:
        raise ValueError(
            "Utilization file must contain at least 3 valid month columns. "
            "Example: Mar'26, Apr'26, May'26."
        )

    return month_columns[-3:]


def calculate_utilization_fields(util_df):
    """
    Calculate utilization fields inside the dataframe.

    These are calculated by the application.
    They are not required in the uploaded Excel.

    Adds:
        Last_3_Month_Avg_Utilization
        Latest_Month_Utilization
        Latest_3_Months_Used
    """
    df = util_df.copy()

    latest_3_months = get_latest_3_month_columns(df)

    for column in latest_3_months:
        df[column] = df[column].apply(
            convert_percentage
        )

    df["Last_3_Month_Avg_Utilization"] = (
        df[latest_3_months]
        .mean(axis=1)
        .round(2)
    )

    latest_month_column = latest_3_months[-1]

    df["Latest_Month_Utilization"] = (
        df[latest_month_column]
        .round(2)
    )

    df["Latest_3_Months_Used"] = ", ".join(
        latest_3_months
    )

    return df


def filter_available_resources(util_df):
    """
    Filter eligible employees.

    Rule:
        Resource Type must be "not dedicated"

        AND

        Last 3-month average utilization must be below 50%

        OR

        Latest month utilization must be 0%
    """
    calculated_df = calculate_utilization_fields(
        util_df
    )

    if "Resource Type" not in calculated_df.columns:
        raise ValueError(
            "Utilization file is missing the 'Resource Type' column."
        )

    resource_type = (
        calculated_df["Resource Type"]
        .astype(str)
        .str.lower()
        .str.strip()
    )

    is_not_dedicated = (
        resource_type == AVAILABLE_RESOURCE_TYPE
    )

    has_low_average_utilization = (
        calculated_df[
            "Last_3_Month_Avg_Utilization"
        ] < UTILIZATION_THRESHOLD
    )

    has_zero_latest_month = (
        calculated_df[
            "Latest_Month_Utilization"
        ] == 0
    )

    eligible_df = calculated_df[
        is_not_dedicated
        &
        (
            has_low_average_utilization
            |
            has_zero_latest_month
        )
    ].copy()

    eligible_df["Availability"] = "Available"

    return eligible_df