import logging

from src.extract.download_stock import download_stock
from src.validation.validate_stock import validate_stock
from src.load.db_loader import insert_stock_data
from src.load.watchlist import get_active_tickers
from src.load.db_setup import setup_database


logger = logging.getLogger(__name__)


def backfill_stock(ticker, period="5y"):

    logger.info("Starting historical backfill for %s", ticker)

    # First attempt: normal download
    stock_data = download_stock(
        ticker,
        repair=False,
        period=period
    )

    # Retry with repair if the initial data is invalid
    if stock_data.empty or not validate_stock(stock_data):

        logger.warning(
            "%s: Initial validation failed. Retrying with repair.",
            ticker
        )

        stock_data = download_stock(
            ticker,
            repair=True,
            period=period
        )

    # Final validation
    if stock_data.empty or not validate_stock(stock_data):
        raise ValueError(
            f"{ticker}: Historical data failed validation."
        )

    # Load validated historical data
    insert_stock_data(stock_data, ticker)

    logger.info(
        "%s: Backfill completed with %s records.",
        ticker,
        len(stock_data)
    )

    return len(stock_data)


def run_backfill(tickers=None, period="5y"):

    if tickers is None:
        tickers = get_active_tickers()

    if not tickers:
        raise RuntimeError("No active tickers found.")

    results = {}

    for ticker in tickers:

        try:
            results[ticker] = backfill_stock(
                ticker,
                period=period
            )

        except Exception:
            logger.exception(
                "Backfill failed for %s",
                ticker
            )
            results[ticker] = None

    return results


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    setup_database()

    results = run_backfill()

    print("\nBACKFILL SUMMARY")

    failed_tickers = []

    for ticker, records in results.items():

        if records is not None:
            print(f"{ticker}: SUCCESS - {records} records")
        else:
            print(f"{ticker}: FAILED")
            failed_tickers.append(ticker)

    if failed_tickers:
        raise SystemExit(1)