const express = require("express");
const router = express.Router();

const { logGesture, getAnalytics } = require("../controllers/gestureController");

router.post("/gestures", logGesture);
router.get("/analytics", getAnalytics);

module.exports = router;
