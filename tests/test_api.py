import json, sys
from pathlib import Path
from fastapi.testclient import TestClient
import jsonschema

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "api"))
from main import app  # noqa: E402

client = TestClient(app)

def test_sample_geojson_matches_schema():
    root = Path(__file__).resolve().parents[1]
    schema = json.loads((root / "schemas/v1/report.schema.json").read_text())
    samples = json.loads((root / "schemas/v1/examples/sample_reports.geojson").read_text())
    for feat in samples["features"]:
        jsonschema.validate(instance=feat, schema=schema)

def test_create_and_confirm_report():
    res = client.post("/api/v1/reports", data={"module": "drainage", "category": "blocked_drain", "severity": "high", "lon": 88.3639, "lat": 22.5726, "description": "Test grate"})
    assert res.status_code == 201
    feat = res.json()
    dup = client.post("/api/v1/reports", data={"module": "drainage", "category": "blocked_drain", "severity": "high", "lon": 88.3640, "lat": 22.5726, "description": "Dup"})
    assert dup.json()["properties"]["duplicate_cluster_id"] == feat["id"]
    conf = client.post(f"/api/v1/reports/{feat['id']}/confirm")
    assert conf.json()["properties"]["confirmations"] == 2
