db = db.getSiblingDB("smart_home");

const homeId = ObjectId("676d1a0000000000000000b1");
const kitchen = { _id: ObjectId("676d1a0000000000000000c2"), name: "Kitchen" };

printjson(db.devices.insertMany([
  { homeId: homeId, room: kitchen, name: "Kitchen thermometer", type: "temperature",
    unit: "C", status: "online", limits: { min: 17.5, max: 28.0 } },
  { homeId: homeId, room: kitchen, name: "Kettle plug", type: "power",
    unit: "W", status: "online", limits: { min: 0, max: 2500 } }
]));
