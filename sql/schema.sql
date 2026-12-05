-- Canonical historical stock prices
CREATE TABLE IF NOT EXISTS stock_prices (
    ticker VARCHAR(10) NOT NULL,
    date DATE NOT NULL,

    open NUMERIC(18,4) NOT NULL,
    high NUMERIC(18,4) NOT NULL,
    low NUMERIC(18,4) NOT NULL,
    close NUMERIC(18,4) NOT NULL,

    adj_close NUMERIC(18,8) NOT NULL,
    volume BIGINT NOT NULL,

    PRIMARY KEY (ticker, date),

    CHECK (open > 0),
    CHECK (high > 0),
    CHECK (low > 0),
    CHECK (close > 0),
    CHECK (adj_close > 0),
    CHECK (volume >= 0),

    CHECK (high >= low),
    CHECK (high >= open),
    CHECK (high >= close),
    CHECK (low <= open),
    CHECK (low <= close)
);

-- Corporate actions
CREATE TABLE IF NOT EXISTS corporate_actions (
    ticker VARCHAR(10) NOT NULL,
    date DATE NOT NULL,

    dividends NUMERIC(18,8) NOT NULL DEFAULT 0,
    stock_splits NUMERIC(18,8) NOT NULL DEFAULT 0,

    PRIMARY KEY (ticker, date),

    CHECK (dividends >= 0),
    CHECK (stock_splits >= 0),
    CHECK (dividends > 0 OR stock_splits > 0)
);

-- Stock watchlist
CREATE TABLE IF NOT EXISTS watchlist (
    ticker VARCHAR(10) PRIMARY KEY,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Initial watchlist
INSERT INTO watchlist (ticker)
VALUES
    ('BBCA'),
    ('BYAN'),
    ('AMMN'),
    ('ASII'),
    ('ICBP'),
    ('BELI'),
    ('KLBF'),
    ('PANI'),
    ('DCII'),
    ('TLKM'),
    ('GIAA')
ON CONFLICT (ticker) DO NOTHING;

CREATE TABLE IF NOT EXISTS market_indices (
    index_symbol VARCHAR(20) NOT NULL,
    date DATE NOT NULL,

    open NUMERIC(18,4) NOT NULL,
    high NUMERIC(18,4) NOT NULL,
    low NUMERIC(18,4) NOT NULL,
    close NUMERIC(18,4) NOT NULL,

    volume BIGINT,

    PRIMARY KEY (index_symbol, date),

    CHECK (open > 0),
    CHECK (high > 0),
    CHECK (low > 0),
    CHECK (close > 0),

    CHECK (high >= low),
    CHECK (high >= open),
    CHECK (high >= close),
    CHECK (low <= open),
    CHECK (low <= close),

    CHECK (volume IS NULL OR volume >= 0)
);