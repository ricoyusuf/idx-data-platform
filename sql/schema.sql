CREATE TABLE IF NOT EXISTS stock_prices (
    ticker VARCHAR(10) NOT NULL,
    date DATE NOT NULL,
    open NUMERIC(12,2),
    high NUMERIC(12,2),
    low NUMERIC(12,2),
    close NUMERIC(12,2),
    volume BIGINT,
    PRIMARY KEY (ticker, date)
);

CREATE TABLE IF NOT EXISTS watchlist (
    ticker VARCHAR(10) PRIMARY KEY,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


INSERT INTO watchlist (ticker)
VALUES
    ('BBCA'), -- Financials
    ('BYAN'), -- Energy
    ('AMMN'), -- Basic Materials
    ('ASII'), -- Industrials
    ('ICBP'), -- Consumer Non-Cyclicals
    ('BELI'), -- Consumer Cyclicals
    ('KLBF'), -- Healthcare
    ('PANI'), -- Properties & Real Estate
    ('DCII'), -- Technology
    ('TLKM'), -- Infrastructures
    ('GIAA')  -- Transportation & Logistics
ON CONFLICT (ticker) DO NOTHING;