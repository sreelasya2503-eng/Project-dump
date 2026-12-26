const handleSocketEvents = (io) => {
    io.on('connection', (socket) => {
        console.log('A user connected:', socket.id);

        socket.on('joinRoom', ({ roomId, username }) => {
            socket.join(roomId);
            io.to(roomId).emit('userJoined', { username });
        });

        socket.on('drawing', ({ roomId, data }) => {
            socket.to(roomId).emit('drawing', data);
        });

        socket.on('guess', ({ roomId, username, guess }) => {
            io.to(roomId).emit('guess', { username, guess });
        });

        socket.on('disconnect', () => {
            console.log('A user disconnected:', socket.id);
        });
    });
};
let hintInterval; // Store the interval ID for clearing it later

const startHintSystem = (roomId, word, io) => {
    let revealedWord = '_ '.repeat(word.length).trim();
    let index = 0;

    hintInterval = setInterval(() => {
        if (index < word.length) {
            const charArray = revealedWord.split(' ');
            charArray[index] = word[index];
            revealedWord = charArray.join(' ');
            io.to(roomId).emit('updateHint', revealedWord);
            index++;
        } else {
            clearInterval(hintInterval);
        }
    }, 10000); // Reveal one character every 10 seconds
};

module.exports = { startHintSystem };
const { startHintSystem } = require('./hintSystem');

socket.on('startGame', ({ roomId, word }) => {
    startHintSystem(roomId, word, io);
    io.to(roomId).emit('gameStarted', { wordLength: word.length });
});

const calculateScore = (timeLeft) => {
    return Math.max(100, timeLeft * 10); // Higher points for faster guesses
};

socket.on('guessWord', ({ roomId, userId, guess, correctWord, timeLeft }) => {
    if (guess.toLowerCase() === correctWord.toLowerCase()) {
        const score = calculateScore(timeLeft);
        io.to(roomId).emit('correctGuess', { userId, score });
    } else {
        io.to(roomId).emit('wrongGuess', { userId, guess });
    }
});
socket.on('nextRound', ({ roomId }) => {
    const room = rooms[roomId]; // Assume rooms is a data structure holding room states
    if (!room) return;

    room.currentRound++;
    if (room.currentRound > room.rounds) {
        io.to(roomId).emit('gameOver', { scores: room.players });
        return;
    }

    room.artistIndex = (room.artistIndex + 1) % room.players.length;
    const newArtist = room.players[room.artistIndex];
    const newWord = selectRandomWord(); // Select a random word from a predefined pool
    room.currentWord = newWord;

    io.to(roomId).emit('newRound', { artist: newArtist, wordLength: newWord.length });
    startHintSystem(roomId, newWord, io);
});
let roundTimers = {}; // Store timers for each room

const startRoundTimer = (roomId, io) => {
    let timeLeft = 60; // 60 seconds per round
    roundTimers[roomId] = setInterval(() => {
        if (timeLeft > 0) {
            timeLeft--;
            io.to(roomId).emit('updateTimer', timeLeft);
        } else {
            clearInterval(roundTimers[roomId]);
            io.to(roomId).emit('roundEnded');
        }
    }, 1000); // Decrement every second
};

socket.on('startRound', ({ roomId }) => {
    startRoundTimer(roomId, io);
});
const endGame = (roomId) => {
    const room = rooms[roomId]; // Assume rooms is a data structure holding room states
    if (!room) return;

    const scores = room.players.map((player) => ({
        username: player.username,
        score: player.score,
    }));

    io.to(roomId).emit('gameOver', {
        winner: scores.reduce((prev, curr) => (prev.score > curr.score ? prev : curr), {}),
        scores,
    });

    delete rooms[roomId]; // Clean up after the game ends
};

socket.on('endGame', ({ roomId }) => {
    endGame(roomId);
});
socket.on('disconnect', () => {
    Object.keys(rooms).forEach((roomId) => {
        const room = rooms[roomId];
        room.players = room.players.filter((player) => player.socketId !== socket.id);

        if (room.players.length === 0) {
            delete rooms[roomId];
        } else {
            io.to(roomId).emit('playerDisconnected', { userId: socket.id });
        }
    });
});
const getLeaderboard = async (req, res) => {
    try {
        const topPlayers = await User.find().sort({ score: -1 }).limit(10);
        res.status(200).json(topPlayers);
    } catch (err) {
        res.status(500).json({ error: 'Failed to fetch leaderboard' });
    }
};
router.get('/leaderboard', getLeaderboard);


module.exports = handleSocketEvents;
