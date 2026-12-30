// Q7 (operation 6). The user checked the bedroom and closes the alert.

db = db.getSiblingDB("smart_home");

printjson(db.alerts.updateOne(
  { _id: ObjectId("676d1a0000000000000000f1"), status: "open" },
  { $set: { status: "closed", resolvedAt: ISODate("2026-12-26T10:05:00Z") } }
));

printjson(db.alerts.findOne(
  { _id: ObjectId("676d1a0000000000000000f1") },
  { _id: 0, status: 1, createdAt: 1, resolvedAt: 1 }
));
