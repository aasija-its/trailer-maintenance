import uuid
import json
import datetime
import os
from database import get_session, setup_keyspace_and_table, insert_repair, fetch_all_repairs, fetch_repair_by_trailer

OUTPUT_DIR = "output"


def prompt(label, required=False):
    while True:
        value = input(f"  {label}: ").strip()
        if value or not required:
            return value
        print(f"  ** {label} is required.")


def collect_repair_record():
    print("\n--- New Trailer Repair/Maintenance Record ---")
    record = {
        "record_id": uuid.uuid4(),
        "trailer_number":     prompt("Trailer #", required=True),
        "trailer_location":   prompt("Trailer Location", required=True),
        "destination":        prompt("Destination"),
        "shipment_number":    prompt("Shipment Number"),
        "carrier":            prompt("Carrier"),
        "current_location":   prompt("Current Location"),
        "driver_name":        prompt("Driver Name"),
        "driver_phone":       prompt("Driver Phone"),
        "repair_description": prompt("Repair / Maintenance Description", required=True),
        "parts_used":         prompt("Parts Used"),
        "mechanic":           prompt("Mechanic"),
        "cost":               float(prompt("Cost (0 if unknown)") or 0),
        "status":             prompt("Status (pending/in-progress/completed)") or "pending",
        "notes":              prompt("Additional Notes"),
        "repair_date":        datetime.datetime.utcnow(),
    }
    return record


def record_to_dict(row):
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


def save_json(data, filename):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)
    print(f"\n  JSON saved to: {filepath}")
    return filepath


def menu():
    print("\n=== Trailer Repair Maintenance System ===")
    print("  1. Add new repair/maintenance record")
    print("  2. View all records (export JSON)")
    print("  3. Search by Trailer #")
    print("  4. Exit")
    return input("Select option: ").strip()


def main():
    print("Connecting to Cassandra...")
    session = get_session()
    setup_keyspace_and_table(session)
    print("Connected and ready.\n")

    while True:
        choice = menu()

        if choice == "1":
            record = collect_repair_record()
            insert_repair(session, record)
            print("\n  Record saved to Cassandra.")

            # Generate JSON for this single record
            record_json = {k: str(v) if isinstance(v, (uuid.UUID, datetime.datetime)) else v
                           for k, v in record.items()}
            timestamp = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            save_json(record_json, f"repair_{record['trailer_number']}_{timestamp}.json")

        elif choice == "2":
            rows = fetch_all_repairs(session)
            if not rows:
                print("\n  No records found.")
            else:
                data = [record_to_dict(r) for r in rows]
                timestamp = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
                save_json(data, f"all_repairs_{timestamp}.json")
                print(f"  Total records: {len(data)}")

        elif choice == "3":
            trailer_num = input("\n  Enter Trailer #: ").strip()
            rows = fetch_repair_by_trailer(session, trailer_num)
            if not rows:
                print(f"\n  No records found for Trailer #{trailer_num}.")
            else:
                data = [record_to_dict(r) for r in rows]
                timestamp = datetime.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
                save_json(data, f"repairs_{trailer_num}_{timestamp}.json")
                print(f"  Found {len(data)} record(s).")

        elif choice == "4":
            print("Goodbye.")
            break
        else:
            print("  Invalid option.")


if __name__ == "__main__":
    main()
