from src.load.db_connection import get_connection


def get_active_tickers():
    """Retrieve all active stock tickers from the watchlist table."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT ticker
                FROM watchlist
                WHERE is_active = TRUE
                ORDER BY ticker;
            """)

            rows = cursor.fetchall()

        return [row[0] for row in rows]

    finally:
        connection.close()