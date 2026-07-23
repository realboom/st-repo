#!/usr/bin/env python3
"""Generate mock KNAQ NDJSON in the exact envelope contract the ingestion notebooks
produce, so the raw DLT tables can read it. One record per line (NDJSON)."""
import json, os

OUT = "/tmp/knaq_mock/files"
os.makedirs(OUT, exist_ok=True)

# ---- EQUIPMENT: payload = API response {"equipment":[...], "next":cursor} ----
# envelope: fetched_at, batch_id, api_url, page_number, next_cursor, status, payload
def equipment_record(dept, batch_id, page_number, next_cursor, items):
    payload = {"equipment": items, "next": next_cursor}
    return {
        "fetched_at": "2026-07-22T09:00:00-07:00",
        "batch_id": batch_id,
        "api_url": f"https://api.knaq.io/1/equipment?department={dept}",
        "page_number": page_number,
        "next_cursor": next_cursor,
        "status": 200,
        "payload": payload,
    }

equip_midam = [
    {"asset_id": "A-1001", "building": "Union Station", "department": "ST Mid-American",
     "equipment_name": "Escalator E1", "equipment_type": "Escalator", "id": "EQ-0001"},
    {"asset_id": "A-1002", "building": "Union Station", "department": "ST Mid-American",
     "equipment_name": "Elevator L1", "equipment_type": "Elevator", "id": "EQ-0002"},
    {"asset_id": "A-1003", "building": "Intl District", "department": "ST Mid-American",
     "equipment_name": "Escalator E2", "equipment_type": "Escalator", "id": "EQ-0003"},
]
equip_schindler = [
    {"asset_id": "A-2001", "building": "Capitol Hill", "department": "ST Schindler",
     "equipment_name": "Elevator L2", "equipment_type": "Elevator", "id": "EQ-1001"},
    {"asset_id": "A-2002", "building": "Northgate", "department": "ST Schindler",
     "equipment_name": "Escalator E3", "equipment_type": "Escalator", "id": "EQ-1002"},
]

# ---- USAGE: payload = {"usage":[...]} ----
def usage_record(dept, batch_id, rows):
    return {
        "fetched_at": "2026-07-22T09:05:00-07:00",
        "batch_id": batch_id,
        "api_url": f"https://api.knaq.io/1/usage?department={dept}",
        "page_number": 1,
        "next_cursor": None,
        "status": 200,
        "payload": {"usage": rows},
    }

def urow(device_id, bldg, name, etype):
    return {
        "device_id": device_id, "building": bldg, "equipment_name": name, "equipment_type": etype,
        "start_date": "2026-07-01", "end_date": "2026-07-01",
        "record_count": 288, "sum_trips": 1440, "avg_trips": 5.0,
        "sum_motor_starts": 2000, "avg_motor_starts": 6.94,
        "sum_runtime": 738.5, "avg_runtime": 2.56,
        "sum_door_cycles": 3100, "avg_door_cycles": 10.76, "utilization": 0.62,
    }

usage_midam = [urow("EQ-0001","Union Station","Escalator E1","Escalator"),
               urow("EQ-0002","Union Station","Elevator L1","Elevator")]
usage_schindler = [urow("EQ-1001","Capitol Hill","Elevator L2","Elevator")]

def write_ndjson(relpath, records):
    full = os.path.join(OUT, relpath)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
    print("wrote", relpath, f"({len(records)} rec)")

# Equipment: notebook lands under knaq_equipment/department=<dept>/batch.ndjson
write_ndjson("knaq_equipment/department=ST Mid-American/batch.ndjson",
             [equipment_record("ST Mid-American", "batch-midam-001", 1, None, equip_midam)])
write_ndjson("knaq_equipment/department=ST Schindler/batch.ndjson",
             [equipment_record("ST Schindler", "batch-schin-001", 1, None, equip_schindler)])
# Usage: under knaq_equipment_usage/department=<dept>/batch.ndjson
write_ndjson("knaq_equipment_usage/department=ST Mid-American/batch.ndjson",
             [usage_record("ST Mid-American", "batch-midam-u01", usage_midam)])
write_ndjson("knaq_equipment_usage/department=ST Schindler/batch.ndjson",
             [usage_record("ST Schindler", "batch-schin-u01", usage_schindler)])
print("done")
