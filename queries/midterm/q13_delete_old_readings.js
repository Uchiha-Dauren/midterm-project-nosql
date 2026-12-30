db = db.getSiblingDB("smart_home");

const limit = ISODate("2026-09-27T10:00:00Z");

print("Old buckets: " + db.readings.countDocuments({ hour: { $lt: limit } }));
printjson(db.readings.deleteMany({ hour: { $lt: limit } }));
