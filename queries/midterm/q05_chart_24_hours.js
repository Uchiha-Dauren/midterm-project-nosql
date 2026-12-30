db = db.getSiblingDB("smart_home");

printjson(db.readings.find(
  {
    deviceId: ObjectId("676d1a0000000000000000d1"),
    hour: { $gt: ISODate("2026-12-25T10:00:00Z"), $lte: ISODate("2026-12-26T10:00:00Z") }
  },
  { _id: 0, hour: 1, count: 1, min: 1, max: 1 }
).sort({ hour: 1 }).toArray());
