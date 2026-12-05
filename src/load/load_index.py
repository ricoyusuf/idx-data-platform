import pandas as pd
from psycopg2.extras import execute_values

from src.load.db_connection import get_connection


def load_index(df, index_symbol="^JKSE"):

    if df.empty:
        print(f"No index data available for {index_symbol}.")
        return 0

    required_columns = [
        "Date",
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    rows = []

    for row in df[required_columns].itertuples(
        index=False,
        name=None
    ):
        date, open_price, high, low, close, volume = row

        # Convert missing Pandas values to Python None
        # PostgreSQL stores None as SQL NULL.
        volume = None if pd.isna(volume) else int(volume)

        rows.append((
            index_symbol,
            pd.Timestamp(date).date(),
            float(open_price),
            float(high),
            float(low),
            float(close),
            volume
        ))

    query = """
        INSERT INTO market_indices (
            index_symbol,
            date,
            open,
            high,
            low,
            close,
            volume
        )
        VALUES %s

        ON CONFLICT (index_symbol, date)
        DO UPDATE SET
            open = EXCLUDED.open,
            high = EXCLUDED.high,
            low = EXCLUDED.low,
            close = EXCLUDED.close,
            volume = EXCLUDED.volume
    """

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

    print(
        f"{index_symbol}: {len(rows)} records loaded successfully."
    )

    return len(rows)