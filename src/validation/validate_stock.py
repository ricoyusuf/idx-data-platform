import numpy as np
import pandas as pd


def validate_stock(df):
    """Validate stock market OHLCV data."""

    required_columns = [
        "Date",
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"
    ]

    # Check input type and empty DataFrame
    if not isinstance(df, pd.DataFrame) or df.empty:
        return False

    # Check required columns
    if not set(required_columns).issubset(df.columns):
        return False

    # Check missing values in required columns
    if df[required_columns].isna().any().any():
        return False

    # Validate dates
    dates = pd.to_datetime(
    df["Date"],
    errors="coerce",
    format="mixed"
)

    if dates.isna().any():
        return False

    # Dates must be unique and ascending
    if dates.duplicated().any():
        return False

    if not dates.is_monotonic_increasing:
        return False

    # Convert OHLCV columns to numeric
    numeric_columns = [
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"
    ]

    numeric_data = df[numeric_columns].apply(
        pd.to_numeric,
        errors="coerce"
    )

    # Reject non-numeric and infinite values
    if numeric_data.isna().any().any():
        return False

    if not np.isfinite(numeric_data.to_numpy(dtype=float)).all():
        return False

    # Stock prices must be positive
    price_columns = ["Open", "High", "Low", "Close"]

    if (numeric_data[price_columns] <= 0).any().any():
        return False

    # Trading volume cannot be negative
    if (numeric_data["Volume"] < 0).any():
        return False

    # Validate OHLC price relationships
    if (numeric_data["High"] < numeric_data["Low"]).any():
        return False

    if (numeric_data["High"] < numeric_data["Open"]).any():
        return False

    if (numeric_data["High"] < numeric_data["Close"]).any():
        return False

    if (numeric_data["Low"] > numeric_data["Open"]).any():
        return False

    if (numeric_data["Low"] > numeric_data["Close"]).any():
        return False

    return True