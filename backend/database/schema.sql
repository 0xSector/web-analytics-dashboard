CREATE TABLE IF NOT EXISTS collection_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    started_at TEXT NOT NULL DEFAULT (datetime('now')),
    finished_at TEXT,
    status TEXT NOT NULL DEFAULT 'running' CHECK(status IN ('running', 'completed', 'failed')),
    total_new_items INTEGER DEFAULT 0,
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS mentions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    collection_run_id INTEGER REFERENCES collection_runs(id),
    source_type TEXT NOT NULL,
    url TEXT NOT NULL,
    page_title TEXT,
    snippet TEXT,
    author TEXT,
    published_at TEXT,
    discovered_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE(source_type, url)
);

CREATE TABLE IF NOT EXISTS mention_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mention_id INTEGER NOT NULL REFERENCES mentions(id) ON DELETE CASCADE,
    key TEXT NOT NULL,
    value TEXT,
    UNIQUE(mention_id, key)
);

CREATE TABLE IF NOT EXISTS sentiment_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mention_id INTEGER NOT NULL UNIQUE REFERENCES mentions(id) ON DELETE CASCADE,
    score REAL NOT NULL,
    label TEXT NOT NULL CHECK(label IN ('positive', 'neutral', 'negative'))
);

CREATE TABLE IF NOT EXISTS domain_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    domain TEXT NOT NULL UNIQUE,
    quality_score INTEGER NOT NULL DEFAULT 0 CHECK(quality_score BETWEEN 0 AND 100),
    category TEXT,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_mentions_source ON mentions(source_type);
CREATE INDEX IF NOT EXISTS idx_mentions_published ON mentions(published_at);
CREATE INDEX IF NOT EXISTS idx_mentions_discovered ON mentions(discovered_at);
CREATE INDEX IF NOT EXISTS idx_mention_metadata_mention ON mention_metadata(mention_id);
CREATE INDEX IF NOT EXISTS idx_sentiment_mention ON sentiment_scores(mention_id);
