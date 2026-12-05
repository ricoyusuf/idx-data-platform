from datetime import timedelta
from pathlib import Path
import logging

from src.load.db_queries import get_latest_index_date
from src.extract.download_index import download_index
from src.validation.validate_index import validate_index
from src.load.load_index import load_index
from src.load.db_setup import setup_database


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw" / "indices"

OVERLAP_DAYS = 45

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)


def run_index_pipeline(index_symbol="^JKSE"):

    try:
        logger.info(
            "Starting pipeline for %s",
            index_symbol
        )

        # Determine download range based on existing database records
        latest_date = get_latest_index_date(index_symbol)

        if latest_date is None:

            # First-time index ingestion
            download_kwargs = {"period": "5y"}

            logger.info(
                "No existing data for %s. "
                "Starting initial 5-year download.",
                index_symbol
            )

        else:

            # Incremental ingestion with 45-calendar-day overlap
            start_date = latest_date - timedelta(
                days=OVERLAP_DAYS
            )

            download_kwargs = {
                "start": start_date.isoformat()
            }

            logger.info(
                "%s: Latest database date is %s. "
                "Downloading from %s.",
                index_symbol,
                latest_date,
                start_date
            )

        # First attempt: normal download
        index_data = download_index(
            index_symbol,
            repair=False,
            **download_kwargs
        )

        logger.info(
            "Initial download completed for %s",
            index_symbol
        )

        is_valid = (
            not index_data.empty
            and validate_index(index_data)
        )

        # Retry with yfinance repair if initial data is invalid
        if not is_valid:

            logger.warning(
                "Initial validation failed for %s. "
                "Retrying with repair=True.",
                index_symbol
            )

            index_data = download_index(
                index_symbol,
                repair=True,
                **download_kwargs
            )

            is_valid = (
                not index_data.empty
                and validate_index(index_data)
            )

            if not is_valid:
                logger.error(
                    "Validation failed after repair for %s. "
                    "No data loaded.",
                    index_symbol
                )
                return False

            logger.info(
                "Validation passed after repair for %s",
                index_symbol
            )

        else:
            logger.info(
                "Initial validation passed for %s",
                index_symbol
            )

        # Report unavailable volume
        missing_volume = int(
            index_data["Volume"].isna().sum()
        )

        logger.info(
            "%s: %d records have unavailable volume",
            index_symbol,
            missing_volume
        )

        # Save accepted extract
        RAW_DIR.mkdir(parents=True, exist_ok=True)

        file_name = f"{index_symbol.replace('^', '')}.csv"
        raw_path = RAW_DIR / file_name

        index_data.to_csv(raw_path, index=False)

        logger.info(
            "Accepted extract saved to %s",
            raw_path
        )

        # Load into PostgreSQL
        records_loaded = load_index(
            index_data,
            index_symbol
        )

        logger.info(
            "Load completed for %s: %d records",
            index_symbol,
            records_loaded
        )

        return True

    except Exception:
        logger.exception(
            "Pipeline failed for %s",
            index_symbol
        )
        return False


if __name__ == "__main__":

    setup_database()

    success = run_index_pipeline()

    if not success:
        raise SystemExit(1)

    logger.info("IHSG pipeline completed successfully")