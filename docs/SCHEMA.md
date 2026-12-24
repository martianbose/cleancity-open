# CleanCity Open GeoJSON Schema v1.0

Every report is a GeoJSON `Feature` validated against `schemas/v1/report.schema.json`.

- **Modules in v1.0:** `drainage`, `public_toilet`
- **Privacy guarantees:** Raw IPs and chat IDs are daily-salted SHA-256 hashed for rate limiting; uploaded photos are re-encoded to WebP with EXIF metadata stripped.
- **Duplicate triage:** Open reports within 25m of the same module/category should prompt for confirmation rather than creating duplicate pins.
