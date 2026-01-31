const mongoose = require("mongoose");

const gestureLogSchema = new mongoose.Schema(
  {
    gesture: { type: String, required: true },
    confidence: { type: Number, default: 0.0 },
    source: { type: String, default: "opencv" },
    userId: { type: String, default: "guest" }
  },
  { timestamps: true }
);

module.exports = mongoose.model("GestureLog", gestureLogSchema);
