db = db.getSiblingDB("smart_home");

printjson(db.users.updateOne(
  { email: "nurlan.demo@example.com", "homeIds.9": { $exists: false } },
  { $addToSet: { homeIds: ObjectId("676d1a0000000000000000b1") } }
));
