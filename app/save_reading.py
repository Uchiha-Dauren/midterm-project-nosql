import sys
from datetime import datetime, timezone

from bson import ObjectId
from pymongo import ReturnDocument, WriteConcern

from db import get_client

DEMO_DEVICE = "676d1a0000000000000000d1"


def save_reading(db, device_id, value, now):
    # 1. remember the last value and get the limits in the same call
    device = db.devices.find_one_and_update(
        {"_id": device_id},
        {"$set": {"lastReading": {"value": value, "time": now}}},
        return_document=ReturnDocument.AFTER,
    )
    if device is None:
        sys.exit("Unknown device")

    # 2. add the value to the bucket of this hour
    db.readings.update_one(
        {"deviceId": device_id, "hour": now.replace(minute=0, second=0, microsecond=0)},
        {"$push": {"values": {"minute": now.minute, "value": value}},
         "$inc": {"count": 1, "sum": value},
         "$min": {"min": value},
         "$max": {"max": value}},
        upsert=True,
    )

    limits = device.get("limits")
    if not limits or limits["min"] <= value <= limits["max"]:
        return "saved"

    # 3. only one open alert per device
    if db.alerts.find_one({"homeId": device["homeId"], "status": "open",
                           "device._id": device_id}):
        return "saved, an open alert already exists"

    # 4. the alert must not be lost
    db.alerts.with_options(write_concern=WriteConcern("majority")).insert_one({
        "homeId": device["homeId"],
        "device": {"_id": device_id, "name": device["name"],
                   "roomName": device["room"]["name"]},
        "type": "too_high" if value > limits["max"] else "too_low",
        "value": value,
        "status": "open",
        "createdAt": now,
        "resolvedAt": None,
    })
    return "saved, alert created"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    value = float(sys.argv[1])
    device_id = ObjectId(sys.argv[2] if len(sys.argv) > 2 else DEMO_DEVICE)
    with get_client() as client:
        print(save_reading(client.smart_home, device_id, value, datetime.now(timezone.utc)))


if __name__ == "__main__":
    main()
