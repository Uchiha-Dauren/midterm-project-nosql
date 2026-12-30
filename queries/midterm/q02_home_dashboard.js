db = db.getSiblingDB("smart_home");

printjson(db.devices.find(
  { homeId: ObjectId("676d1a0000000000000000b1") },
  { _id: 0, name: 1, "room.name": 1, status: 1, "lastReading.value": 1, unit: 1 }
).sort({ "room.name": 1, name: 1 }).limit(20).toArray());
