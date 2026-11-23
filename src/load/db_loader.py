import pandas as pd
from psycopg2.extras import execute_values
from src.load.db_connection import get_connection

def insert_stock_data(df, ticker):

    if df.empty:
        print(f"No data available for {ticker}. Skipping load.")
        return

    required_columns = [
        "Date",
        "Open",
        "High",
        "Low",
        "Close",
        "Adj Close",
        "Volume",
        "Dividends",
        "Stock Splits"
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Prepare historical price records
    price_columns = [
        "Date", "Open", "High", "Low",
        "Close", "Adj Close", "Volume"
    ]

    price_rows = []

    for row in df[price_columns].itertuples(
        index=False, name=None
    ):
        date, open_price, high, low, close, adj_close, volume = row

        price_rows.append((
            ticker,
            pd.Timestamp(date).date(),
            float(open_price),
            float(high),
            float(low),
            float(close),
            float(adj_close),
            int(volume)
        ))

    # Prepare corporate action records
    action_rows = []

    for date, dividend, split in df[
        ["Date", "Dividends", "Stock Splits"]
    ].itertuples(index=False, name=None):

        if pd.isna(dividend) or pd.isna(split):
            raise ValueError(
                f"Missing corporate action value for {ticker}"
            )

        dividend = float(dividend)
        split = float(split)

        # Store only actual corporate action events
        if dividend != 0 or split != 0:
            action_rows.append((
                ticker,
                pd.Timestamp(date).date(),
                dividend,
                split
            ))

    price_query = """
        INSERT INTO stock_prices
            (ticker, date, open, high, low, close, adj_close, volume)
        VALUES %s
        ON CONFLICT (ticker, date)
        DO UPDATE SET
            open = EXCLUDED.open,
            high = EXCLUDED.high,
            low = EXCLUDED.low,
            close = EXCLUDED.close,
            adj_close = EXCLUDED.adj_close,
            volume = EXCLUDED.volume
    """

    action_query = """
        INSERT INTO corporate_actions
            (ticker, date, dividends, stock_splits)
        VALUES %s
        ON CONFLICT (ticker, date)
        DO UPDATE SET
            dividends = EXCLUDED.dividends,
            stock_splits = EXCLUDED.stock_splits
    """

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # Load price data
            execute_values(
                cursor,
                price_query,
                price_rows,
                page_size=1000
            )

            # Load corporate actions if available
            if action_rows:
                execute_values(
                    cursor,
                    action_query,
                    action_rows,
                    page_size=1000
                )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    print(
        f"{ticker}: {len(price_rows)} price records and "
        f"{len(action_rows)} corporate action records loaded."
    )