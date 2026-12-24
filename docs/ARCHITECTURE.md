# Architecture Overview (v1.0)

```mermaid
flowchart LR
    subgraph Clients["Clients & Channels"]
        WEB["Leaflet Map UI\n(web/map-app/index.html)"]
        TG["Telegram Bot\n(Webhook)"]
        WA["WhatsApp Bot\n(Schema Enum Only)"]
    end

    subgraph API["FastAPI Backend (api/main.py)"]
        RL["Daily-Salted SHA-256\nRate Limiter"]
        VAL["Payload & Schema Check\n(schemas/v1/report.schema.json)"]
        IMG["Media Sanitizer\nEXIF Strip -> WebP"]
        DUP["25m Dedup Triage\n(Haversine in v1.0)"]
        CONF["Confirm Endpoint\nPOST .../confirm"]
        READ["GeoJSON Feed\nGET /api/v1/reports"]
    end

    subgraph ActiveStore["Active v1.0 Runtime State"]
        MEM[("In-Memory Reports\n_reports_memory")]
        FS[("Sanitized Media\n/uploads/*.webp")]
    end

    subgraph Scaffold["Scaffolded / Planned"]
        PG[("PostgreSQL + PostGIS\napi/db/init.sql\n(ST_DWithin target)")]
        P23["Phase 2-3 Layers\nCanals & Water Pipes"]
    end

    subgraph Consumers["Consumers"]
        MAP["Live Audit Map\n(Drainage & Toilets)"]
        GAP["Gap Mapping\n(missing_toilet Filter)"]
    end

    WEB -->|"POST /api/v1/reports\n+ optional image"| RL
    TG -->|"Webhook payload"| RL
    WA -.->|"Supported by schema,\nno v1.0 handler"| VAL

    RL --> VAL
    VAL --> IMG
    VAL --> DUP
    DUP <-->|"Lookup / cluster_id"| MEM
    IMG --> FS
    MEM -->|"Save feature"| MEM

    WEB -->|"Confirm duplicate"| CONF
    CONF <--> MEM

    READ <--> MEM
    WEB -->|"Fetch FeatureCollection"| READ
    FS -.->|"Static /uploads mount"| MAP
    READ --> MAP
    READ --> GAP

    MEM -.->|"Not yet wired\nin api/main.py"| PG
    PG -.-> P23
```
