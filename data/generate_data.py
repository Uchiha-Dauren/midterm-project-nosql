import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

random.seed(2524)
OUT = Path(__file__).parent

NOW = datetime(2026, 12, 26, 10, 0, tzinfo=timezone.utc)   # "current hour" of the data set
START = datetime(2026, 9, 1, tzinfo=timezone.utc)          # oldest data


def oid(kind, n):
    return {"$oid": f"676d1a{kind}{n:016x}"}


def fixed(tail):
    """The same _id values as in the Assignment 3 sample documents."""
    return {"$oid": "676d1a" + tail.rjust(18, "0")}


def date(d):
    return {"$date": d.strftime("%Y-%m-%dT%H:%M:%SZ")}


def random_time(days_from=START, days_to=NOW):
    seconds = int((days_to - days_from).total_seconds())
    return days_from + timedelta(seconds=random.randrange(seconds))


FIRST = ["Aigerim", "Alikhan", "Aruzhan", "Nurlan", "Dana", "Yerlan", "Madina", "Timur",
         "Aisulu", "Sanzhar", "Kamila", "Arman", "Zhanel", "Daniyar", "Assel", "Bekzat"]
LAST = ["Sadykova", "Omarov", "Nurlanova", "Kassymov", "Akhmetova", "Iskakov",
        "Zhumabayeva", "Seitkali", "Abenova", "Tulegenov"]
CITIES = (["Astana"] * 10) + (["Almaty"] * 7) + (["Shymkent"] * 2) + ["Karaganda"]
STREETS = ["Turan Avenue", "Abay Street", "Dostyk Street", "Kabanbay Batyr Avenue",
           "Satpayev Street", "Uly Dala Avenue", "Syganak Street", "Auezov Street"]
HOME_NAMES = ["Family apartment", "Flat", "Country house", "Parents home", "Studio", "Townhouse"]
ROOM_NAMES = ["Bedroom", "Kitchen", "Living room", "Hall", "Bathroom", "Kids room", "Office"]

# type: unit, device name, limits, normal value range
TYPES = {
    "temperature": ("C", "thermometer", (17.5, 26.5), (20.0, 25.0)),
    "humidity": ("%", "humidity sensor", (30.0, 65.0), (38.0, 55.0)),
    "power": ("W", "smart plug", (0.0, 2500.0), (5.0, 900.0)),
    "motion": ("", "motion sensor", None, (0, 1)),
    "smoke": ("", "smoke sensor", None, (0, 0)),
}
TYPE_WEIGHTS = [34, 24, 22, 12, 8]

# ---------- homes ----------
homes = []
room_no = 0
for h in range(1, 41):
    if h == 1:
        homes.append({
            "_id": fixed("b1"), "name": "Family apartment",
            "address": {"city": "Astana", "street": "Turan Avenue 37"},
            "rooms": [{"_id": fixed("c1"), "name": "Bedroom", "floor": 1},
                      {"_id": fixed("c2"), "name": "Kitchen", "floor": 1},
                      {"_id": fixed("c3"), "name": "Living room", "floor": 1}],
        })
        continue
    rooms = []
    for name in random.sample(ROOM_NAMES, random.choice([2, 3, 3, 4, 4, 5])):
        room_no += 1
        rooms.append({"_id": oid("c0", room_no), "name": name,
                      "floor": random.choice([1, 1, 1, 2])})
    homes.append({
        "_id": fixed("b2") if h == 2 else oid("b0", h),
        "name": random.choice(HOME_NAMES),
        "address": {"city": random.choice(CITIES),
                    "street": f"{random.choice(STREETS)} {random.randint(1, 120)}"},
        "rooms": rooms,
    })

# ---------- users (every home has at least one user) ----------
users = [{"_id": fixed("a1"), "fullName": "Aigerim Sadykova",
          "email": "aigerim.sadykova@example.com", "phone": "+77015550142",
          "homeIds": [fixed("b1"), fixed("b2")]}]
users.append({"_id": fixed("a2"), "fullName": "Nurlan Sadykov", "email": "nurlan.demo@example.com",
              "phone": "+77015550143", "homeIds": [fixed("b2")]})
for n in range(3, 101):
    first, last = random.choice(FIRST), random.choice(LAST)
    home_index = n + 1 if n + 1 < len(homes) else random.randrange(len(homes))
    home_ids = [homes[home_index]["_id"]]
    if random.random() < 0.12:
        second = random.choice(homes)["_id"]
        if second not in home_ids:
            home_ids.append(second)
    user = {"_id": oid("a0", n), "fullName": f"{first} {last}",
            "email": f"{first}.{last}{n}@example.com".lower(), "homeIds": home_ids}
    if random.random() < 0.85:
        user["phone"] = f"+7701555{n:04d}"
    users.append(user)

# ---------- devices ----------
devices = []


def add_device(_id, home, room, kind, name=None, status="online"):
    unit, label, limits, _ = TYPES[kind]
    device = {"_id": _id, "homeId": home["_id"],
              "room": {"_id": room["_id"], "name": room["name"]},
              "name": name or f"{room['name']} {label}",
              "type": kind, "unit": unit, "status": status}
    if limits:
        device["limits"] = {"min": limits[0], "max": limits[1]}
    devices.append(device)


demo = homes[0]
add_device(fixed("d1"), demo, demo["rooms"][0], "temperature", "Bedroom thermometer")
add_device(fixed("d2"), demo, demo["rooms"][1], "humidity", "Kitchen humidity sensor")
add_device(fixed("d3"), demo, demo["rooms"][1], "smoke")
add_device(fixed("d4"), demo, demo["rooms"][2], "power")
add_device(fixed("d5"), demo, demo["rooms"][2], "motion")
add_device(fixed("d6"), demo, demo["rooms"][2], "temperature", status="offline")

device_no = 100
for index, home in enumerate(homes[1:], start=2):
    # a few big homes and many small ones
    per_room = 4 if index % 10 == 0 else random.choice([1, 2, 2, 2, 3])
    for room in home["rooms"]:
        for kind in random.choices(list(TYPES), TYPE_WEIGHTS, k=per_room):
            device_no += 1
            status = "offline" if random.random() < 0.05 else "online"
            add_device(oid("d0", device_no), home, room, kind, status=status)


# ---------- readings (one document = one device, one hour) ----------
def value_for(kind, base):
    low, high = TYPES[kind][3]
    if kind == "motion":
        return float(random.random() < 0.15)
    if kind == "smoke":
        return 0.0
    step = (high - low) * 0.02
    return round(min(high, max(low, base + random.uniform(-step, step))), 1)


def bucket(_id, device, hour, values):
    numbers = [v["value"] for v in values]
    return {"_id": _id, "deviceId": device["_id"], "hour": date(hour), "values": values,
            "count": len(values), "sum": round(sum(numbers), 1),
            "min": min(numbers), "max": max(numbers)}


readings = []


def add_full_bucket(device, hour):
    low, high = TYPES[device["type"]][3]
    base = random.uniform(low, high)
    values = [{"minute": m, "value": value_for(device["type"], base)} for m in range(60)]
    readings.append(bucket(oid("e0", len(readings) + 100), device, hour, values))


# demo thermometer: the sample bucket, the last 24 hours and 30 days of history
thermometer = devices[0]
readings.append(bucket(fixed("e1"), thermometer, NOW, [
    {"minute": 0, "value": 22.5}, {"minute": 1, "value": 23.4}, {"minute": 2, "value": 27.3}]))
thermometer["lastReading"] = {"value": 27.3, "time": date(NOW + timedelta(minutes=2))}
for back in range(1, 25):
    add_full_bucket(thermometer, NOW - timedelta(hours=back))
for day in range(2, 31):
    for hour in (1, 7, 13, 19):
        add_full_bucket(thermometer, NOW.replace(hour=hour) - timedelta(days=day))
for days_back in (95, 100, 110):                        # older than 90 days
    add_full_bucket(thermometer, NOW - timedelta(days=days_back))

# all other devices: the current bucket and a few hours between September and December
for device in devices[1:]:
    kind = device["type"]
    low, high = TYPES[kind][3]
    last_hour = NOW if device["status"] == "online" else NOW - timedelta(days=random.randint(2, 20))
    base = random.uniform(low, high)
    values = [{"minute": m, "value": value_for(kind, base)} for m in range(3)]
    readings.append(bucket(oid("e0", len(readings) + 100), device, last_hour, values))
    device["lastReading"] = {"value": values[-1]["value"],
                             "time": date(last_hour + timedelta(minutes=2))}
    hours = set()
    while len(hours) < 3:
        hour = random_time(START, last_hour - timedelta(days=1)).replace(minute=0, second=0)
        hours.add(hour)
    for hour in sorted(hours):
        add_full_bucket(device, hour)


# ---------- alerts ----------
def alert(_id, device, kind, value, created, resolved):
    return {"_id": _id, "homeId": device["homeId"],
            "device": {"_id": device["_id"], "name": device["name"],
                       "roomName": device["room"]["name"]},
            "type": kind, "value": value, "status": "closed" if resolved else "open",
            "createdAt": date(created), "resolvedAt": date(resolved) if resolved else None}


def bad_value(device):
    kind = device["type"]
    if kind == "smoke":
        return "smoke", 1.0
    if kind == "motion":
        return "motion", 1.0
    low, high = TYPES[kind][2]
    if kind != "power" and random.random() < 0.3:
        return "too_low", round(low - random.uniform(0.5, 6), 1)
    return "too_high", round(high + random.uniform(0.5, 6 if kind != "power" else 800), 1)


alerts = [alert(fixed("f1"), thermometer, "too_high", 27.3, NOW + timedelta(minutes=2), None)]
# popular and rare: device number i gets weight 1 / (i + 1)
shuffled = devices[6:]
random.shuffle(shuffled)
weights = [1 / (i + 1) for i in range(len(shuffled))]
for n, device in enumerate(random.choices(shuffled, weights, k=560), start=100):
    kind, value = bad_value(device)
    created = random_time(START, NOW - timedelta(days=1))
    resolved = created + timedelta(minutes=random.randint(3, 600))
    alerts.append(alert(oid("f0", n), device, kind, value, created, resolved))
# history of the demo home
for n, device in enumerate(random.choices(devices[:5], k=25), start=700):
    kind, value = bad_value(device)
    created = random_time(START, NOW - timedelta(days=1))
    alerts.append(alert(oid("f0", n), device, kind, value, created,
                        created + timedelta(minutes=random.randint(3, 600))))
# some alerts are still open, at most one per device
for n, device in enumerate(random.sample(devices[6:], 24), start=800):
    kind, value = bad_value(device)
    alerts.append(alert(oid("f0", n), device, kind, value,
                        random_time(NOW - timedelta(days=5), NOW), None))

for name, docs in [("users", users), ("homes", homes), ("devices", devices),
                   ("readings", readings), ("alerts", alerts)]:
    with open(OUT / f"{name}.json", "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(d, separators=(",", ":")) for d in docs) + "\n]\n")
    print(f"{name}: {len(docs)}")
