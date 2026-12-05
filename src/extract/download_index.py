import pandas as pd
import yfinance as yf

REQUIRED_COLUMNS = [
    "Date",
    "Open",
    "High",
    "Low",
    "Close",
    "Volume"
]

def download_index(
    index_symbol="^JKSE",
    repair=False,
    period=None,
    start=None,
    end=None
):
    """
    Download historical market index data from Yahoo Finance.
    """

    if period is not None and (start is not None or end is not None):
        raise ValueError("Use either period or start/end, not both.")

    download_args = {
        "repair": repair,
        "auto_adjust": False,
        "actions": False,
        "progress": False
    }

    if start is not None or end is not None:

        if start is not None:
            download_args["start"] = start

        if end is not None:
            download_args["end"] = end
    else:
        download_args["period"] = period or "5y"

    index_data = yf.download(
        index_symbol,
        **download_args
    )

    if index_data is None or index_data.empty:
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    # Flatten Yahoo Finance MultiIndex columns
    if isinstance(index_data.columns, pd.MultiIndex):
        index_data.columns = index_data.columns.get_level_values(0)

    index_data = index_data.reset_index()

    # Keep only required index data
    missing_columns = (
        set(REQUIRED_COLUMNS) - set(index_data.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing index columns: {missing_columns}"
        )

    index_data = index_data[REQUIRED_COLUMNS]

    # Convert volume to nullable integer
    index_data["Volume"] = pd.to_numeric(
        index_data["Volume"],
        errors="raise"
    ).astype("Int64")

    # Treat provider-reported zero volume as unavailable
    index_data.loc[
        index_data["Volume"].eq(0).fillna(False),
        "Volume"
    ] = pd.NA

    # Ensure dates are in ascending order
    index_data = (
        index_data.sort_values("Date"). reset_index(drop=True)
    )

    return index_data

if __name__ == "__main__":
    df = download_index("^JKSE", period="5y")

    print("Records:", len(df))
    print("First date:", df["Date"].min())
    print("Last date:", df["Date"].max())
    print(df.tail())