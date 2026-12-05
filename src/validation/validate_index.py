import pandas as pd
import numpy as np


def validate_index(df):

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

    # Validate OHLC prices
    price_columns = ["Open", "High", "Low", "Close"]

    numeric_prices = df[price_columns].apply(
        pd.to_numeric,
        errors="coerce"
    )

    # No missing price values
    if numeric_prices.isna().any().any():
        return False

    price_values = numeric_prices.to_numpy(
        dtype="float64"
    )

    # Reject infinite or invalid prices
    if not np.isfinite(price_values).all():
        return False

    if (numeric_prices <= 0).any().any():
        return False

    # Validate OHLC relationships
    if (
        numeric_prices["High"] < numeric_prices["Low"]
    ).any():
        return False

    if (
        numeric_prices["High"] < numeric_prices["Open"]
    ).any():
        return False

    if (
        numeric_prices["High"] < numeric_prices["Close"]
    ).any():
        return False

    if (
        numeric_prices["Low"] > numeric_prices["Open"]
    ).any():
        return False

    if (
        numeric_prices["Low"] > numeric_prices["Close"]
    ).any():
        return False

    # Volume is optional, but available values must be valid
    volume = pd.to_numeric(
        df["Volume"],
        errors="coerce"
    )

    invalid_volume = (
        df["Volume"].notna()
        & volume.isna()
    )

    if invalid_volume.any():
        return False

    available_volume = volume.dropna()

    volume_values = available_volume.to_numpy(
        dtype="float64"
    )

    if not np.isfinite(volume_values).all():
        return False

    if (available_volume < 0).any():
        return False

    return True