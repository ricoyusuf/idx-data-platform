from src.load.db_connection import get_connection


def get_latest_stock_date(ticker):
    """Retrieve the most recent stored date for a stock."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT MAX(date)
                FROM stock_prices
                WHERE ticker = %s;
                """,
                (ticker,)
            )

            result = cursor.fetchone()

        return result[0] if result else None

    finally:
        connection.close()

def get_latest_index_date(index_symbol="^JKSE"):
    """Retrieve the latest stored date for a market index."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT MAX(date)
                FROM market_indices
                WHERE index_symbol = %s;
                """,
                (index_symbol,)
            )

            result = cursor.fetchone()

            return result[0] if result else None

    finally:
        connection.close()