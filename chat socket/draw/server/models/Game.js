const mongoose = require('mongoose');

const gameSchema = new mongoose.Schema({
    roomId: { type: mongoose.Schema.Types.ObjectId, ref: 'Room', required: true },
    players: [{ type: mongoose.Schema.Types.ObjectId, ref: 'User' }],
    word: { type: String, required: true },
    timer: { type: Number, default: 60 },
    guesses: [{ playerId: String, guess: String }],
    completed: { type: Boolean, default: false },
});

module.exports = mongoose.model('Game', gameSchema);
