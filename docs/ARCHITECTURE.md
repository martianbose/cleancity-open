# Architecture Overview (v1.0)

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
