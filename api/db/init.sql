CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS reports (
    id TEXT PRIMARY KEY,
    schema_version TEXT NOT NULL DEFAULT '1.0.0',
    module TEXT NOT NULL CHECK (module IN ('drainage', 'public_toilet')),
    category TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    status TEXT NOT NULL DEFAULT 'reported' CHECK (status IN ('reported', 'verified', 'in_progress', 'resolved')),
    description TEXT NOT NULL DEFAULT '',
    media_url TEXT,
    media_exif_stripped BOOLEAN NOT NULL DEFAULT TRUE,
    duplicate_cluster_id TEXT,
    source TEXT NOT NULL CHECK (source IN ('web_anonymous', 'telegram_bot', 'whatsapp_bot')),
    confirmations INTEGER NOT NULL DEFAULT 1,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    geom GEOGRAPHY(Point, 4326) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_reports_geom ON reports USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_reports_status_module ON reports (status, module);
