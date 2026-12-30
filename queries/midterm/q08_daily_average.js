db = db.getSiblingDB("smart_home");

printjson(db.readings.aggregate([
  { $match: {
      deviceId: ObjectId("676d1a0000000000000000d1"),
      hour: { $gt: ISODate("2026-11-26T10:00:00Z") }
  }},
  { $group: {
      _id: { $dateToString: { format: "%Y-%m-%d", date: "$hour" } },
      sum: { $sum: "$sum" },
      count: { $sum: "$count" }
  }},
  { $project: { _id: 0, day: "$_id", average: { $round: [{ $divide: ["$sum", "$count"] }, 1] } } },
  { $sort: { day: -1 } },
  { $limit: 7 }          // the report shows the last 7 days; remove to see all 30
]).toArray());
