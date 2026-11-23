SELECT
    ticker,
    date,
    open,
    high,
    low,
    close,
    adj_close,
    volume,
    previous_close,
    previous_adj_close,
    daily_price_return,
    daily_total_return,
    ma_5,
    ma_20,
    distance_ma20,
    trend,
    ma20_category
FROM stock_analysis
WHERE ticker = %s
ORDER BY date DESC;