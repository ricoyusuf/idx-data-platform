import pandas as pd
import pytest

from src.load.db_connection import get_connection
from src.load.db_loader import insert_stock_data
from decimal import Decimal

@pytest.fixture
def db_test_ticker():

    ticker = "TEST_DUAL"

    def cleanup():
        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM corporate_actions WHERE ticker = %s",
                    (ticker,)
                )

                cursor.execute(
                    "DELETE FROM stock_prices WHERE ticker = %s",
                    (ticker,)
                )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    cleanup()

    yield ticker

    cleanup()


@pytest.fixture
def test_market_data():

    return pd.DataFrame({
        "Date": ["2099-01-01", "2099-01-02"],
        "Open": [100, 105],
        "High": [110, 115],
        "Low": [95, 100],
        "Close": [105, 110],
        "Adj Close": [104.5, 109.5],
        "Volume": [1000, 2000],
        "Dividends": [0.5, 0.0],
        "Stock Splits": [0.0, 2.0]
    })


def test_insert_stock_data(db_test_ticker, test_market_data):

    insert_stock_data(test_market_data, db_test_ticker)

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT ticker, date, open, high, low,
                       close, adj_close, volume
                FROM stock_prices
                WHERE ticker = %s
                ORDER BY date
            """, (db_test_ticker,))

            price_result = cursor.fetchall()

            cursor.execute("""
                SELECT ticker, date, dividends, stock_splits
                FROM corporate_actions
                WHERE ticker = %s
                ORDER BY date
            """, (db_test_ticker,))

            action_result = cursor.fetchall()

    finally:
        connection.close()

    # Verify daily prices
    assert len(price_result) == 2
    assert price_result[0][0] == db_test_ticker
    assert price_result[0][1].isoformat() == "2099-01-01"
    assert price_result[0][5] == 105
    assert price_result[0][6] == 104.5

    # Verify corporate actions
    assert len(action_result) == 2
    assert action_result[0][2] == Decimal("0.5")
    assert action_result[1][3] == Decimal("2.0")


def test_upsert_stock_data(db_test_ticker, test_market_data):

    insert_stock_data(test_market_data, db_test_ticker)

    updated_df = test_market_data.copy()

    # Update existing price and dividend
    updated_df.loc[0, "Close"] = 106
    updated_df.loc[0, "Adj Close"] = 105.7
    updated_df.loc[0, "Dividends"] = 1.25

    insert_stock_data(updated_df, db_test_ticker)

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT close, adj_close
                FROM stock_prices
                WHERE ticker = %s
                ORDER BY date
            """, (db_test_ticker,))

            price_result = cursor.fetchall()

            cursor.execute("""
                SELECT dividends, stock_splits
                FROM corporate_actions
                WHERE ticker = %s
                ORDER BY date
            """, (db_test_ticker,))

            action_result = cursor.fetchall()

    finally:
        connection.close()

    # No duplicate records
    assert len(price_result) == 2
    assert len(action_result) == 2

    # Verify updated prices
    assert price_result[0][0] == Decimal("106")
    assert price_result[0][1] == Decimal("105.7")

    # Verify updated corporate action
    assert action_result[0][0] == 1.25