import yfinance as yf 
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"

def download_stock(ticker, repair=False, period=None, start=None, end=None):
    if period is not None and (start is not None or end is not None):
        raise ValueError("Use either period or start/end, not both.")

    download_args = {
        "repair": repair,
        "progress": False,
        "auto_adjust": False,
        "actions": True
         }

    if start is not None or end is not None:
        if start is not None:
            download_args["start"] = start

        if end is not None:
            download_args["end"] = end
    else:
        download_args["period"] = period or "1mo"

    stock_data = yf.download(
        f"{ticker}.JK",
        **download_args
    )

    if stock_data is None or stock_data.empty:
        return pd.DataFrame(
            columns=[
                "Date",
                "Adj Close",
                "Close",
                "Dividends",
                "High",
                "Low",
                "Open",
                "Stock Splits",
                "Volume"
            ]
        )

    stock_data.columns = stock_data.columns.get_level_values(0)
    stock_data = stock_data.reset_index()

    return stock_data

if __name__ == "__main__":
    download_stock("BBCA", period="5y")