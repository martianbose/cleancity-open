# Architecture Overview (v1.0)

1. Ingestion: Anonymous web map pin drops and Telegram webhook payloads hit FastAPI.
2. Triage: Daily-salted SHA-256 rate limiting + 25m spatial duplicate check.
3. Media Privacy: Uploads are validated, EXIF-transposed, stripped of metadata, resized to 1280px max, and encoded to WebP.
4. Storage & Delivery: GeoJSON FeatureCollection endpoints power the Leaflet map.
