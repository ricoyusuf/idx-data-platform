import pandas as pd
import pytest

from src.validation.validate_stock import validate_stock


@pytest.fixture
def valid_df():
    return pd.DataFrame({
        "Date": ["2025-01-01", "2026-01-01"],
        "Open": [98, 100],
        "High": [105, 103],
        "Low": [95, 99],
        "Close": [100, 101],
        "Volume": [1000, 3000]
    })


def test_valid_data(valid_df):
    assert validate_stock(valid_df)


def test_empty_data(valid_df):
    test_df = valid_df.iloc[0:0]
    assert not validate_stock(test_df)


def test_missing_value(valid_df):
    test_df = valid_df.copy()
    test_df.loc[0, "Close"] = None
    assert not validate_stock(test_df)


def test_missing_column(valid_df):
    test_df = valid_df.drop(columns=["Volume"])
    assert not validate_stock(test_df)


def test_unsorted_date(valid_df):
    test_df = valid_df.copy()
    test_df.loc[0, "Date"] = "2027-01-01"
    assert not validate_stock(test_df)


def test_duplicate_date(valid_df):
    test_df = valid_df.copy()
    test_df.loc[1, "Date"] = test_df.loc[0, "Date"]
    assert not validate_stock(test_df)


def test_invalid_high_price(valid_df):
    test_df = valid_df.copy()
    test_df.loc[0, "High"] = 90
    assert not validate_stock(test_df)


def test_invalid_low_price(valid_df):
    test_df = valid_df.copy()
    test_df.loc[0, "Low"] = 101
    assert not validate_stock(test_df)


def test_negative_price(valid_df):
    test_df = valid_df.copy()
    test_df.loc[0, "Close"] = -10
    assert not validate_stock(test_df)


def test_negative_volume(valid_df):
    test_df = valid_df.copy()
    test_df.loc[0, "Volume"] = -100
    assert not validate_stock(test_df)


def test_invalid_date(valid_df):
    test_df = valid_df.copy()
    test_df.loc[0, "Date"] = "invalid-date"
    assert not validate_stock(test_df)


def test_non_numeric_price(valid_df):
    test_df = valid_df.copy()

    # Allow the column to contain different data types
    test_df["Close"] = test_df["Close"].astype("object")

    # Introduce invalid data
    test_df.loc[0, "Close"] = "invalid"

    assert not validate_stock(test_df)


def test_optional_column_with_missing_value(valid_df):
    test_df = valid_df.copy()
    test_df["Repaired?"] = [False, None]
    assert validate_stock(test_df)