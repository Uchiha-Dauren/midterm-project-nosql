db = db.getSiblingDB("smart_home");

printjson(db.alerts.insertOne(
  {
    homeId: ObjectId("676d1a0000000000000000b1"),
    device: { _id: ObjectId("676d1a0000000000000000d2"),
              name: "Kitchen humidity sensor", roomName: "Kitchen" },
    type: "too_high",
    value: 71.0,
    status: "open",
    createdAt: ISODate("2026-12-26T10:04:00Z"),
    resolvedAt: null
  },
  { writeConcern: { w: "majority" } }
));
