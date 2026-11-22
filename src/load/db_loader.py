from src.load.db_connection import get_connection
from psycopg2.extras import execute_values

def insert_stock_data(df, ticker):

    if df.empty:
        print(f"No data available for {ticker}. Skipping load.")
        return

    query = """
        INSERT INTO stock_prices
            (ticker, date, open, high, low, close, volume)
        VALUES %s
        ON CONFLICT (ticker, date)
        DO UPDATE SET
            open = EXCLUDED.open,
            high = EXCLUDED.high,
            low = EXCLUDED.low,
            close = EXCLUDED.close,
            volume = EXCLUDED.volume
    """

    rows = [
        (
            ticker,
            row.Date,
            row.Open,
            row.High,
            row.Low,
            row.Close,
            row.Volume,
        )
        for row in df.itertuples(index=False)
    ]

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            execute_values(
                cursor,
                query,
                rows,
                page_size=1000
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    print(f"{ticker}: {len(rows)} records loaded successfully.")
