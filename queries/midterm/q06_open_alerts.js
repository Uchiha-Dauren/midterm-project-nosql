db = db.getSiblingDB("smart_home");

printjson(db.alerts.find(
  {
    homeId: ObjectId("676d1a0000000000000000b1"),
    status: { $in: ["open"] },
    $nor: [{ type: "motion" }]
  },
  { _id: 0, "device.name": 1, "device.roomName": 1, type: 1, value: 1, createdAt: 1 }
).sort({ createdAt: -1 }).limit(20).toArray());
