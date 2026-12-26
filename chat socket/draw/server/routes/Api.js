const express = require('express');
const { createRoom, joinRoom, getRoomDetails } = require('../controllers/gameController');

const router = express.Router();

// Game Routes
router.post('/room', createRoom);
router.post('/room/join', joinRoom);
router.get('/room/:id', getRoomDetails);

module.exports = router;
