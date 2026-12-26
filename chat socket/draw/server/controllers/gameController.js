const Room = require('../models/Room');
const User = require('../models/User');

// Create a new room
const createRoom = async (req, res) => {
    try {
        const { name, rounds } = req.body;
        const room = new Room({ name, rounds });
        await room.save();
        res.status(201).json(room);
    } catch (err) {
        res.status(500).json({ error: 'Failed to create room' });
    }
};

// Join an existing room
const joinRoom = async (req, res) => {
    try {
        const { roomId, username } = req.body;
        const room = await Room.findById(roomId);
        if (!room) return res.status(404).json({ error: 'Room not found' });

        const user = new User({ username });
        room.players.push(user._id);
        await room.save();
        await user.save();

        res.status(200).json({ room, user });
    } catch (err) {
        res.status(500).json({ error: 'Failed to join room' });
    }
};

// Get room details
const getRoomDetails = async (req, res) => {
    try {
        const room = await Room.findById(req.params.id).populate('players');
        if (!room) return res.status(404).json({ error: 'Room not found' });
        res.status(200).json(room);
    } catch (err) {
        res.status(500).json({ error: 'Failed to fetch room details' });
    }
};

module.exports = { createRoom, joinRoom, getRoomDetails };
