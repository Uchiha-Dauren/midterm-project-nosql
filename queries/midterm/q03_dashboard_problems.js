db = db.getSiblingDB("smart_home");

printjson(db.devices.find(
  {
    homeId: ObjectId("676d1a0000000000000000b1"),
    $and: [
      { type: { $not: { $in: ["motion", "smoke"] } } },
      { $or: [
        { status: { $ne: "online" } },
        { type: "temperature", "lastReading.value": { $gt: 26.5 } }
      ]}
    ]
  },
  { _id: 0, name: 1, "room.name": 1, status: 1, "lastReading.value": 1 }
).toArray());
