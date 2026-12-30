import sys

from bson import ObjectId

from db import get_client

DEMO_HOME = "676d1a0000000000000000b1"


def dashboard(db, home_id):
    return list(db.devices.find(
        {"homeId": home_id},
        {"_id": 0, "name": 1, "room.name": 1, "unit": 1, "status": 1, "lastReading": 1},
    ).sort([("room.name", 1), ("name", 1)]))


def main():
    home_id = ObjectId(sys.argv[1] if len(sys.argv) > 1 else DEMO_HOME)
    with get_client() as client:
        for d in dashboard(client.smart_home, home_id):
            last = d.get("lastReading", {}).get("value", "-")
            print(f"{d['room']['name']:12} {d['name']:28} {last!s:>7} {d['unit']:2} {d['status']}")


if __name__ == "__main__":
    main()
