db = db.getSiblingDB("smart_home");

function orphans(collection, localField, from, stages = []) {
  const result = db[collection].aggregate([
    ...stages,
    { $lookup: { from: from, localField: localField, foreignField: "_id", as: "found" } },
    { $match: { found: { $size: 0 } } },
    { $count: "n" }
  ]).toArray();
  print(`${collection}.${localField} -> ${from}: ${result.length ? result[0].n : 0} orphans`);
}

orphans("users", "homeIds", "homes", [{ $unwind: "$homeIds" }]);
orphans("devices", "homeId", "homes");
orphans("readings", "deviceId", "devices");
orphans("alerts", "homeId", "homes");
orphans("alerts", "device._id", "devices");

const badRooms = db.devices.aggregate([
  { $lookup: { from: "homes", localField: "homeId", foreignField: "_id", as: "home" } },
  { $match: { $expr: { $not: { $in: ["$room._id", { $first: "$home.rooms._id" }] } } } },
  { $count: "n" }
]).toArray();
print(`devices.room._id -> homes.rooms: ${badRooms.length ? badRooms[0].n : 0} orphans`);
