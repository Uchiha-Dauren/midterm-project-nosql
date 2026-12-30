db = db.getSiblingDB("smart_home");

const deviceId = ObjectId("676d1a0000000000000000d1");

printjson(db.readings.updateOne(
  { deviceId: deviceId, hour: ISODate("2026-12-26T10:00:00Z") },
  {
    $push: { values: { minute: 3, value: 27.1 } },
    $inc: { count: 1, sum: 27.1 },
    $min: { min: 27.1 },
    $max: { max: 27.1 }
  },
  { upsert: true }
));

printjson(db.devices.updateOne(
  { _id: deviceId },
  { $set: { lastReading: { value: 27.1, time: ISODate("2026-12-26T10:03:00Z") } } }
));
