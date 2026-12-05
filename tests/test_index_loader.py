import pandas as pd
import pytest
from decimal import Decimal

from src.load.db_connection import get_connection
from src.load.load_index import load_index


@pytest.fixture
def db_test_index():

    index_symbol = "TEST_INDEX"

    def cleanup():
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    DELETE FROM market_indices
                    WHERE index_symbol = %s
                    """,
                    (index_symbol,)
                )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    cleanup()

    yield index_symbol

    cleanup()


@pytest.fixture
def test_index_df():

    return pd.DataFrame({
        "Date": ["2099-01-01", "2099-01-02"],
        "Open": [100, 105],
        "High": [110, 115],
        "Low": [95, 100],
        "Close": [105, 110],
        "Volume": pd.Series(
            [1000000, pd.NA],
            dtype="Int64"
        )
    })


def test_insert_index_data(db_test_index, test_index_df):

    records_loaded = load_index(
        test_index_df,
        db_test_index
    )

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    index_symbol,
                    date,
                    open,
                    high,
                    low,
                    close,
                    volume
                FROM market_indices
                WHERE index_symbol = %s
                ORDER BY date
                """,
                (db_test_index,)
            )

            result = cursor.fetchall()

    finally:
        connection.close()

    assert records_loaded == 2
    assert len(result) == 2

    assert result[0][0] == db_test_index
    assert result[0][1].isoformat() == "2099-01-01"
    assert result[0][5] == Decimal("105")
    assert result[0][6] == 1000000

    # Missing Pandas volume must become SQL NULL
    assert result[1][6] is None


def test_upsert_index_data(db_test_index, test_index_df):

    load_index(test_index_df, db_test_index)

    updated_df = test_index_df.copy()

    updated_df.loc[0, "Close"] = 106
    updated_df.loc[0, "Volume"] = 1500000

    load_index(updated_df, db_test_index)

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT close, volume
                FROM market_indices
                WHERE index_symbol = %s
                ORDER BY date
                """,
                (db_test_index,)
            )

            result = cursor.fetchall()

    finally:
        connection.close()

    # No duplicate records
    assert len(result) == 2

    # Existing record should be updated
    assert result[0][0] == Decimal("106")
    assert result[0][1] == 1500000


def test_empty_dataframe():

    result = load_index(pd.DataFrame(), "TEST_INDEX")

    assert result == 0


def test_missing_required_column(db_test_index):

    test_df = pd.DataFrame({
        "Date": ["2099-01-01"],
        "Open": [100],
        "High": [110],
        "Low": [95],
        "Close": [105]
    })

    with pytest.raises(ValueError, match="Missing required columns"):
        load_index(test_df, db_test_index)