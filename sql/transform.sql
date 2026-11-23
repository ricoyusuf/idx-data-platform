CREATE OR REPLACE VIEW stock_analysis AS

WITH price_history AS (
    SELECT
        sp.ticker,
        sp.date,
        sp.open,
        sp.high,
        sp.low,
        sp.close,
        sp.adj_close,
        sp.volume,

        COALESCE(ca.dividends, 0) AS dividends,
        COALESCE(ca.stock_splits, 0) AS stock_splits,

        LAG(sp.close) OVER (
            PARTITION BY sp.ticker
            ORDER BY sp.date
        ) AS previous_close,

        LAG(sp.adj_close) OVER (
            PARTITION BY sp.ticker
            ORDER BY sp.date
        ) AS previous_adj_close,

        COUNT(sp.close) OVER (
            PARTITION BY sp.ticker
            ORDER BY sp.date
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ) AS price_count_5,

        AVG(sp.close) OVER (
            PARTITION BY sp.ticker
            ORDER BY sp.date
            ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
        ) AS ma_5,

        COUNT(sp.close) OVER (
            PARTITION BY sp.ticker
            ORDER BY sp.date
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ) AS price_count_20,

        AVG(sp.close) OVER (
            PARTITION BY sp.ticker
            ORDER BY sp.date
            ROWS BETWEEN 19 PRECEDING AND CURRENT ROW
        ) AS ma_20

    FROM stock_prices sp

    LEFT JOIN corporate_actions ca
        ON sp.ticker = ca.ticker
        AND sp.date = ca.date
),

calculated_metrics AS (
    SELECT
        *,

        CASE
            WHEN price_count_5 = 5 THEN ma_5
        END AS valid_ma_5,

        CASE
            WHEN price_count_20 = 20 THEN ma_20
        END AS valid_ma_20,

        close - previous_close AS daily_gain,

        ROUND(
            (close - previous_close)
            / NULLIF(previous_close, 0) * 100,
            4
        ) AS daily_price_return,

        ROUND(
            (adj_close - previous_adj_close)
            / NULLIF(previous_adj_close, 0) * 100,
            4
        ) AS daily_total_return

    FROM price_history
),

final_metrics AS (
    SELECT
        *,
        (close - valid_ma_20)
        / NULLIF(valid_ma_20, 0) * 100 AS distance_ma20

    FROM calculated_metrics
)

SELECT
    ticker,
    date,

    open,
    high,
    low,
    close,
    adj_close,
    volume,

    dividends,
    stock_splits,

    previous_close,
    previous_adj_close,

    daily_gain,
    daily_price_return,
    daily_total_return,

    valid_ma_5 AS ma_5,
    valid_ma_20 AS ma_20,

    CASE
        WHEN valid_ma_20 IS NULL THEN 'No Signal'
        WHEN close > valid_ma_20 THEN 'Above MA20'
        ELSE 'Below MA20'
    END AS trend,

    distance_ma20,

    CASE
        WHEN distance_ma20 IS NULL THEN 'No Signal'
        WHEN distance_ma20 < -2 THEN 'Far Below MA20'
        WHEN distance_ma20 <= 2 THEN 'Near MA20'
        ELSE 'Far Above MA20'
    END AS ma20_category

FROM final_metrics;