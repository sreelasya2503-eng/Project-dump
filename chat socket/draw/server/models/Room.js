const mongoose = require('mongoose');

const roomSchema = new mongoose.Schema({
    name: { type: String, required: true },
    players: [{ type: mongoose.Schema.Types.ObjectId, ref: 'User' }],
    rounds: { type: Number, default: 3 },
    currentRound: { type: Number, default: 0 },
    artistIndex: { type: Number, default: 0 },
    word: { type: String, default: '' },
});

module.exports = mongoose.model('Room', roomSchema);
