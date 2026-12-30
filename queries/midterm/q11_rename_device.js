db = db.getSiblingDB("smart_home");

const deviceId = ObjectId("676d1a0000000000000000d2");
const newName = "Humidity near the stove";

printjson(db.devices.updateOne({ _id: deviceId }, { $set: { name: newName } }));

printjson(db.alerts.updateMany(
  { "device._id": deviceId, status: "open" },
  { $set: { "device.name": newName } }
));
