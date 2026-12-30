db = db.getSiblingDB("smart_home");

try {
  db.alerts.insertOne({
    homeId: ObjectId("676d1a0000000000000000b1"),
    device: { _id: ObjectId("676d1a0000000000000000d1"),
              name: "Bedroom thermometer", roomName: "Bedroom" },
    type: "too_high",
    value: 27.3,
    status: "new",
    createdAt: ISODate("2026-12-26T10:02:00Z"),
    resolvedAt: null
  });
} catch (e) {
  print(e.name + ": " + e.message);
  printjson(e.errInfo.details);
}
