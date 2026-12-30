db = db.getSiblingDB("smart_home");

const user = db.users.findOne(
  { email: "aigerim.sadykova@example.com" },
  { _id: 0, fullName: 1, homeIds: 1 }
);
printjson(user);

printjson(db.homes.find(
  { _id: { $in: user.homeIds } },
  { _id: 0, name: 1, "address.city": 1, "address.street": 1 }
).toArray());
