const GestureLog = require("../models/GestureLog");

// POST /api/gestures
const logGesture = async (req, res) => {
  try {
    const { gesture, confidence, source, userId } = req.body;

    if (!gesture) {
      return res.status(400).json({ message: "gesture is required" });
    }

    const newLog = await GestureLog.create({
      gesture,
      confidence: confidence ?? 0.0,
      source: source ?? "opencv",
      userId: userId ?? "guest"
    });

    return res.status(201).json({ message: "Logged", data: newLog });
  } catch (err) {
    return res.status(500).json({ message: err.message });
  }
};

// GET /api/analytics
const getAnalytics = async (req, res) => {
  try {
    const total = await GestureLog.countDocuments();

    const grouped = await GestureLog.aggregate([
      {
        $group: {
          _id: "$gesture",
          count: { $sum: 1 }
        }
      },
      { $sort: { count: -1 } }
    ]);

    return res.json({
      totalEvents: total,
      gestureCounts: grouped.map((g) => ({ gesture: g._id, count: g.count }))
    });
  } catch (err) {
    return res.status(500).json({ message: err.message });
  }
};

module.exports = { logGesture, getAnalytics };
