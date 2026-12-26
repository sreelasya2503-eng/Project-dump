const express = require('express');
const Room = require('../models/Room');
const { startGame } = require('../controllers/gameController');

const router = express.Router();

router.post('/create', async (req, res) => {
  const { name, rounds, timer } = req.body;
  try {
    const room = new Room({ name, rounds, timer });
    await room.save();
    res.status(201).json(room);
  } catch (error) {
    res.status(400).json({ error: error.message });
  }
});

router.get('/:roomId/start', async (req, res) => {
  try {
    const result = await startGame(req.params.roomId);
    res.json(result);
  } catch (error) {
    res.status(400).json({ error: error.message });
  }
});

module.exports = router;
