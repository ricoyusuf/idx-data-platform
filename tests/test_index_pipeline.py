from datetime import date, timedelta

import pandas as pd

import src.pipeline_index as pipeline


def sample_index_df():
    return pd.DataFrame({
        "Date": pd.to_datetime(["2026-12-01"]),
        "Open": [5200],
        "High": [5250],
        "Low": [5150],
        "Close": [5230],
        "Volume": pd.Series([pd.NA], dtype="Int64")
    })


def test_initial_backfill(monkeypatch):
    """No database history should trigger a 5-year backfill."""

    test_df = sample_index_df()
    captured = {}

    monkeypatch.setattr(
        pipeline,
        "get_latest_index_date",
        lambda symbol: None
    )

    def mock_download(symbol, repair=False, **kwargs):
        captured.update(kwargs)
        captured["repair"] = repair
        return test_df

    monkeypatch.setattr(
        pipeline, "download_index", mock_download
    )
    monkeypatch.setattr(
        pipeline, "validate_index", lambda df: True
    )
    monkeypatch.setattr(
        pipeline, "load_index", lambda df, symbol: len(df)
    )

    result = pipeline.run_index_pipeline()

    assert result is True
    assert captured["period"] == "5y"
    assert captured["repair"] is False


def test_incremental_ingestion(monkeypatch):
    """Existing history should trigger a 45-calendar-day overlap."""

    latest_date = date(2026, 12, 4)
    test_df = sample_index_df()
    captured = {}

    monkeypatch.setattr(
        pipeline,
        "get_latest_index_date",
        lambda symbol: latest_date
    )

    def mock_download(symbol, repair=False, **kwargs):
        captured.update(kwargs)
        captured["repair"] = repair
        return test_df

    monkeypatch.setattr(
        pipeline, "download_index", mock_download
    )
    monkeypatch.setattr(
        pipeline, "validate_index", lambda df: True
    )
    monkeypatch.setattr(
        pipeline, "load_index", lambda df, symbol: len(df)
    )

    result = pipeline.run_index_pipeline()

    expected_start = (
        latest_date - timedelta(days=45)
    ).isoformat()

    assert result is True
    assert captured["start"] == expected_start
    assert captured["repair"] is False


def test_repair_fallback(monkeypatch):
    """Invalid initial data should trigger repair=True."""

    latest_date = date(2026, 12, 4)
    test_df = sample_index_df()
    download_attempts = []

    monkeypatch.setattr(
        pipeline,
        "get_latest_index_date",
        lambda symbol: latest_date
    )

    def mock_download(symbol, repair=False, **kwargs):
        download_attempts.append(repair)
        return test_df

    validation_results = iter([False, True])

    monkeypatch.setattr(
        pipeline, "download_index", mock_download
    )
    monkeypatch.setattr(
        pipeline,
        "validate_index",
        lambda df: next(validation_results)
    )
    monkeypatch.setattr(
        pipeline, "load_index", lambda df, symbol: len(df)
    )

    result = pipeline.run_index_pipeline()

    assert result is True
    assert download_attempts == [False, True]


def test_failure_after_repair(monkeypatch):
    """Pipeline should fail if both validation attempts fail."""

    latest_date = date(2026, 12, 4)
    test_df = sample_index_df()

    monkeypatch.setattr(
        pipeline,
        "get_latest_index_date",
        lambda symbol: latest_date
    )

    monkeypatch.setattr(
        pipeline, "download_index",
        lambda symbol, repair=False, **kwargs: test_df
    )
    monkeypatch.setattr(
        pipeline, "validate_index", lambda df: False
    )

    def unexpected_load(df, symbol):
        raise AssertionError("Invalid data must not be loaded.")

    monkeypatch.setattr(
        pipeline, "load_index", unexpected_load
    )

    result = pipeline.run_index_pipeline()

    assert result is False