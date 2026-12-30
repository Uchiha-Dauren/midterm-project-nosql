db = db.getSiblingDB("smart_home");

const fs = require("fs");
const alerts = EJSON.parse(fs.readFileSync("data/alerts.json", "utf8"));
const result = db.alerts.insertMany(alerts);
print("Inserted alerts: " + Object.keys(result.insertedIds).length);
