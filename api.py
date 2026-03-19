import uuid
import json
import datetime
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from database import get_session, setup_keyspace_and_table, insert_repair, fetch_all_repairs, fetch_repair_by_trailer
from fastapi.responses import JSONResponse

app = FastAPI(title="Trailer Maintenance API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
)

session = None

@app.on_event("startup")
def startup():
    global session
    session = get_session()
    setup_keyspace_and_table(session)


class RepairRecord(BaseModel):
    trailer_number: str
    trailer_location: str
    destination: Optional[str] = ""
    shipment_number: Optional[str] = ""
    carrier: Optional[str] = ""
    current_location: Optional[str] = ""
    driver_name: Optional[str] = ""
    driver_phone: Optional[str] = ""
    repair_description: str
    parts_used: Optional[str] = ""
    mechanic: Optional[str] = ""
    cost: Optional[float] = 0.0
    status: Optional[str] = "pending"
    notes: Optional[str] = ""


def row_to_dict(row):
    return {
        "record_id":          str(row.record_id),
        "trailer_number":     row.trailer_number,
        "trailer_location":   row.trailer_location,
        "destination":        row.destination,
        "shipment_number":    row.shipment_number,
        "carrier":            row.carrier,
        "current_location":   row.current_location,
        "driver_name":        row.driver_name,
        "driver_phone":       row.driver_phone,
        "repair_description": row.repair_description,
        "parts_used":         row.parts_used,
        "mechanic":           row.mechanic,
        "cost":               row.cost,
        "status":             row.status,
        "notes":              row.notes,
        "repair_date":        row.repair_date.isoformat() if row.repair_date else None,
    }


@app.post("/repairs", status_code=201)
def create_repair(record: RepairRecord):
    row = {
        "record_id":          uuid.uuid4(),
        "trailer_number":     record.trailer_number,
        "trailer_location":   record.trailer_location,
        "destination":        record.destination,
        "shipment_number":    record.shipment_number,
        "carrier":            record.carrier,
        "current_location":   record.current_location,
        "driver_name":        record.driver_name,
        "driver_phone":       record.driver_phone,
        "repair_description": record.repair_description,
        "parts_used":         record.parts_used,
        "mechanic":           record.mechanic,
        "cost":               record.cost,
        "status":             record.status,
        "notes":              record.notes,
        "repair_date":        datetime.datetime.utcnow(),
    }
    insert_repair(session, row)
    row["record_id"] = str(row["record_id"])
    row["repair_date"] = row["repair_date"].isoformat()
    return row


@app.get("/repairs")
def get_all_repairs():
    rows = fetch_all_repairs(session)
    return [row_to_dict(r) for r in rows]


@app.get("/repairs/search/{trailer_number}")
def search_by_trailer(trailer_number: str):
    rows = fetch_repair_by_trailer(session, trailer_number)
    if not rows:
        raise HTTPException(status_code=404, detail="No records found for this trailer.")
    return [row_to_dict(r) for r in rows]


@app.get("/repairs/{trailer_number}/export")
def export_json(trailer_number: str):
    rows = fetch_repair_by_trailer(session, trailer_number)
    if not rows:
        raise HTTPException(status_code=404, detail="No records found.")
    data = [row_to_dict(r) for r in rows]
    os.makedirs("output", exist_ok=True)
    filename = f"output/repairs_{trailer_number}_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, "w") as f:
        json.dump(data, f, indent=2)
    return JSONResponse(content=data)
