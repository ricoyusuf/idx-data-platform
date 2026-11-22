from datetime import timedelta
from src.load.db_queries import get_latest_stock_date
from src.extract.download_stock import download_stock
from src.validation.validate_stock import validate_stock
from src.transform.transform_stock import transform_stock
from src.load.load_stock import load_stock
from src.load.db_setup import setup_database
from src.load.watchlist import get_active_tickers
from pathlib import Path
import logging

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)

def run_pipeline(ticker):
    try:
        logger.info("Starting pipeline for %s", ticker)

        # Determine the download range based on existing database records
        latest_date = get_latest_stock_date(ticker)

        if latest_date is None:
            # First-time stock ingestion
            download_kwargs = {"period": "5y"}

            logger.info(
                "No existing data for %s. Starting initial 5-year download.",
                ticker
            )

        else:
            # Incremental ingestion with 45-day overlap
            start_date = latest_date - timedelta(days=45)

            download_kwargs = {
                "start": start_date.isoformat()
            }

            logger.info(
                "%s: Latest database date is %s. "
                "Downloading from %s.",
                ticker,
                latest_date,
                start_date
            )

        # First attempt: normal download
        stock_data = download_stock(
            ticker,
            repair=False,
            **download_kwargs
        )

        logger.info("Initial download completed for %s", ticker)

        is_valid = (
            not stock_data.empty
            and validate_stock(stock_data)
        )

        # Retry with yfinance repair if initial data is invalid
        if not is_valid:
            logger.warning(
                "Initial validation failed for %s. Retrying with repair=True.",
                ticker,
            )

            stock_data = download_stock(
            ticker,
            repair=True,
            **download_kwargs
            )

            is_valid = (
                not stock_data.empty
                and validate_stock(stock_data)
            )

            if not is_valid:
                logger.error(
                    "Validation failed after repair for %s. "
                    "No raw data saved.",
                    ticker,
                )
                return False

            logger.info(
                "Validation passed after repair for %s",
                ticker,
            )

            if "Repaired?" in stock_data.columns:
                repaired_count = int(
                    stock_data["Repaired?"]
                    .fillna(False)
                    .sum()
                )

                logger.info(
                    "yfinance marked %d repaired rows for %s",
                    repaired_count,
                    ticker,
                )
        else:
            logger.info(
                "Initial validation passed for %s",
                ticker,
            )

        # Save only the data that passed validation
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        raw_path = RAW_DIR / f"{ticker}.csv"
        stock_data.to_csv(raw_path, index=False)

        logger.info("Accepted extract saved to %s", raw_path)

        df = transform_stock(stock_data)
        logger.info("Transform completed for %s", ticker)

        load_stock(df, ticker)
        logger.info("Load completed for %s", ticker)

        return True

    except Exception:
        logger.exception("Pipeline failed for %s", ticker)
        return False

def run_all_stocks(tickers=None):
    if tickers is None:
        tickers = get_active_tickers()

    if not tickers:
        raise RuntimeError("No active tickers found in watchlist.")
    
    log = {}
    for ticker in tickers:
        log[ticker] = run_pipeline(ticker)
    return log




if __name__ == "__main__":
    setup_database()

    result = run_all_stocks()
    failed_tickers = []

    for ticker, status in result.items():
        if status:
            print(ticker, ": SUCCESS")
        else:
            print(ticker, ": FAILED")
            failed_tickers.append(ticker)

    if failed_tickers:
        logger.error(
            "Pipeline failed for tickers: %s",
            ", ".join(failed_tickers)
        )
        raise SystemExit(1)

    logger.info(
        "All %d tickers processed successfully",
        len(result)
    )