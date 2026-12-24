# CleanCity Open

## Overview

**CleanCity Open** is an open-source civic technology project that helps cities, neighborhoods, and community groups keep public spaces clean, functional, and well-maintained. It focuses on two everyday infrastructure needs in **v1.0**—**drainage and waterlogging** and **public toilet audits**—using a shared geospatial format that can expand to rivers, canals, and underground water pipes in later releases.

Most reporting tools fail because they ask too much of residents up front. CleanCity Open removes sign-up walls so anyone can drop a pin on a map or send a location through a messaging webhook, while still protecting privacy and keeping map data trustworthy.

## What Is Being Delivered in v1.0

- **Public Toilet Audits & Gap Mapping:** Log conditions at existing restrooms (cleanliness, water, lighting, accessibility) and flag underserved areas (`category: "missing_toilet"`) so local authorities can prioritize building new toilets where footfall demands them.
- **Standardized GeoJSON Schema (`schemas/v1/report.schema.json`):** A documented data contract for sanitation and utility reports, complete with sample records (`schemas/v1/examples/sample_reports.geojson`) so municipalities, researchers, and contributors can integrate without custom glue code.
- **Zero-Friction Reporting Channels:** Support for anonymous web map submissions and a Telegram webhook endpoint so citizens can log issues in seconds without creating an account.
- **Spam & Duplicate Triage:** Built-in rate limiting using daily-salted SHA-256 hashes (no raw IP or chat-ID storage) plus a 25-meter proximity check and community confirmation flow (`reported` -> `verified` -> `in_progress` -> `resolved`).
- **Privacy-First Media Pipeline:** An upload processor that validates image types, corrects orientation, strips EXIF metadata, resizes images, and converts them to lightweight WebP files.
- **Backend API & Spatial Database Foundation:** A FastAPI service (`api/main.py`) paired with a PostgreSQL/PostGIS initialization script (`api/db/init.sql`) and `docker-compose.yml` for repeatable local setup.
- **Interactive Map Starter & Verification:** A lightweight Leaflet web interface (`web/map-app/index.html`), automated tests (`tests/test_api.py`), and a GitHub Actions workflow (`.github/workflows/ci.yml`) to validate schemas and code on every push.

## Planned Expansion (Post-v1.0)

- **Phase 2 — Rivers & Canals:** Support for `LineString` and `Polygon` geometries to track dumping zones, blockages, and cleanup drives.
- **Phase 3 — Underground Water Pipes:** Asset layers and maintenance tracking for leaks, pressure drops, and municipal sync.

## System Architecture

```mermaid
flowchart LR
    W[Leaflet Web Map] --> R[Rate Limiter]
    T[Telegram Bot] --> R
    R --> D[25m Duplicate Check]
    R --> M[EXIF Strip to WebP]
    D --> DB[(PostGIS)]
    M --> FS[(Uploads)]
    DB --> MAP[Live Map]
    DB --> GAP[Gap Mapping]
```

## Repository Structure

- `schemas/v1/` — Standardized GeoJSON JSON Schema & mock examples
- `api/` — FastAPI backend, PostGIS schema, image sanitization, Telegram webhook
- `web/map-app/` — Anonymous reporting map (Leaflet)
- `tests/` — Schema validation and API tests
- `docs/` — Architecture and schema notes

## License

MIT
