import pandas as pd
import pytest

from src.validation.validate_index import validate_index


@pytest.fixture
def valid_index_df():

    return pd.DataFrame({
        "Date": [
            "2026-01-05",
            "2026-01-06",
            "2026-01-07"
        ],
        "Open": [100, 101, 102],
        "High": [105, 106, 107],
        "Low": [98, 99, 100],
        "Close": [103, 104, 105],
        "Volume": pd.Series(
            [1000, pd.NA, 3000],
            dtype="Int64"
        )
    })


def test_valid_index_data(valid_index_df):
    assert validate_index(valid_index_df)


def test_missing_volume_is_allowed(valid_index_df):
    assert validate_index(valid_index_df)


def test_empty_dataframe():
    assert not validate_index(pd.DataFrame())


def test_missing_required_column(valid_index_df):
    test_df = valid_index_df.drop(columns=["Close"])
    assert not validate_index(test_df)


def test_missing_ohlc_value(valid_index_df):
    test_df = valid_index_df.copy()
    test_df.loc[0, "Close"] = None
    assert not validate_index(test_df)


def test_invalid_date(valid_index_df):
    test_df = valid_index_df.copy()
    test_df.loc[0, "Date"] = "invalid"
    assert not validate_index(test_df)


def test_duplicate_date(valid_index_df):
    test_df = valid_index_df.copy()
    test_df.loc[1, "Date"] = test_df.loc[0, "Date"]
    assert not validate_index(test_df)


def test_unsorted_date(valid_index_df):
    test_df = valid_index_df.copy()
    test_df.loc[0, "Date"] = "2026-01-08"
    assert not validate_index(test_df)


def test_invalid_high_price(valid_index_df):
    test_df = valid_index_df.copy()
    test_df.loc[0, "High"] = 90
    assert not validate_index(test_df)


def test_negative_volume(valid_index_df):
    test_df = valid_index_df.copy()
    test_df.loc[0, "Volume"] = -100
    assert not validate_index(test_df)


def test_negative_price(valid_index_df):
    test_df = valid_index_df.copy()
    test_df.loc[0, "Close"] = -10
    assert not validate_index(test_df)