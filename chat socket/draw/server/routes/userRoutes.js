const express = require('express');
const router = express.Router();
const User = require('../models/User');
const Room = require('../models/Room');

// Register a user
router.post('/register', async (req, res) => {
  const { username, roomId } = req.body;
  try {
    const user = new User({ username, room: roomId });
    await user.save();

    const room = await Room.findById(roomId);
    if (room) {
      room.users.push(user._id);
      await room.save();
    }

    res.status(201).json(user);
  } catch (error) {
    res.status(400).json({ error: error.message });
  }
});

module.exports = router;
