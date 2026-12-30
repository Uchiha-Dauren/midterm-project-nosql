db = db.getSiblingDB("smart_home");

const strict = { validationLevel: "strict", validationAction: "error" };
const name50 = { bsonType: "string", minLength: 1, maxLength: 50 };
const deviceTypes = ["temperature", "humidity", "power", "motion", "smoke"];

db.createCollection("users", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["fullName", "email", "homeIds"],
    properties: {
      fullName: { bsonType: "string", minLength: 2, maxLength: 100 },
      email: { bsonType: "string", pattern: "^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$" },
      phone: { bsonType: "string", pattern: "^\\+[0-9]+$" },
      homeIds: { bsonType: "array", maxItems: 10, uniqueItems: true,
                 items: { bsonType: "objectId" } }
    }
  }},
  ...strict
});

db.createCollection("homes", {
  validator: { $jsonSchema: {
    bsonType: "object",
    required: ["name", "address", "rooms"],
    properties: {
      name: name50,
      address: {
        bsonType: "object",
        required: ["city", "street"],
        properties: {
          city: { bsonType: "string", minLength: 1 },
          street: { bsonType: "string", minLength: 1 }
        }
      },
      rooms: {
        bsonType: "array", minItems: 1, maxItems: 20,
        items: {
          bsonType: "object",
          required: ["_id", "name", "floor"],
          properties: {
            _id: { bsonType: "objectId" },
            name: name50,
            floor: { bsonType: "number", minimum: -2, maximum: 50 }
          }
        }
      }
    }
  }},
  ...strict
});

db.createCollection("devices", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["homeId", "room", "name", "type", "unit", "status"],
      properties: {
        homeId: { bsonType: "objectId" },
        room: {
          bsonType: "object",
          required: ["_id", "name"],
          properties: { _id: { bsonType: "objectId" }, name: name50 }
        },
        name: name50,
        type: { enum: deviceTypes },
        unit: { enum: ["C", "%", "W", ""] },
        status: { enum: ["online", "offline"] },
        limits: {
          bsonType: "object",
          required: ["min", "max"],
          properties: { min: { bsonType: "number" }, max: { bsonType: "number" } }
        },
        lastReading: {
          bsonType: "object",
          required: ["value", "time"],
          properties: {
            value: { bsonType: "number", minimum: -50, maximum: 10000 },
            time: { bsonType: "date" }
          }
        }
      }
    },
    // if a device has limits, min must be smaller than max
    $expr: { $or: [
      { $eq: [{ $type: "$limits" }, "missing"] },
      { $lt: ["$limits.min", "$limits.max"] }
    ]}
  },
  ...strict
});

db.createCollection("readings", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["deviceId", "hour", "values", "count", "sum", "min", "max"],
      properties: {
        deviceId: { bsonType: "objectId" },
        hour: { bsonType: "date" },
        values: {
          bsonType: "array", minItems: 1, maxItems: 60,
          items: {
            bsonType: "object",
            required: ["minute", "value"],
            properties: {
              minute: { bsonType: "number", minimum: 0, maximum: 59 },
              value: { bsonType: "number", minimum: -50, maximum: 10000 }
            }
          }
        },
        count: { bsonType: "number", minimum: 1, maximum: 60 },
        sum: { bsonType: "number" },
        min: { bsonType: "number" },
        max: { bsonType: "number" }
      }
    },
    // the computed field count must be equal to the length of the array
    $expr: { $eq: ["$count", { $size: { $ifNull: ["$values", []] } }] }
  },
  ...strict
});

db.createCollection("alerts", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["homeId", "device", "type", "value", "status", "createdAt", "resolvedAt"],
      properties: {
        homeId: { bsonType: "objectId" },
        device: {
          bsonType: "object",
          required: ["_id", "name", "roomName"],
          properties: { _id: { bsonType: "objectId" }, name: name50, roomName: name50 }
        },
        type: { enum: ["too_high", "too_low", "smoke", "motion"] },
        value: { bsonType: "number" },
        status: { enum: ["open", "closed"] },
        createdAt: { bsonType: "date" },
        resolvedAt: { bsonType: ["date", "null"] }
      }
    },
    // open alert: resolvedAt is null; closed alert: resolvedAt is a date
    $expr: { $or: [
      { $and: [{ $eq: ["$status", "open"] }, { $eq: ["$resolvedAt", null] }] },
      { $and: [{ $eq: ["$status", "closed"] }, { $eq: [{ $type: "$resolvedAt" }, "date"] }] }
    ]}
  },
  ...strict
});

// indexes from Assignment 3 (the TTL index is left for later, see the report)
db.users.createIndex({ email: 1 }, { unique: true });
db.users.createIndex({ homeIds: 1 });
db.devices.createIndex({ homeId: 1 });
db.readings.createIndex({ deviceId: 1, hour: 1 }, { unique: true });
db.alerts.createIndex({ homeId: 1, status: 1, createdAt: -1 });

print("Collections: " + db.getCollectionNames().sort().join(", "));
