const express = require('express');
const mongoose = require('mongoose');
const http = require('http');
const { Server } = require('socket.io');
const cors = require('cors');
const dotenv = require('dotenv');
const apiRoutes = require('./routes/Api');
const handleSocketEvents = require('./utils/socketEvents');

dotenv.config();

const app = express();
const server = http.createServer(app);
const io = new Server(server, { cors: { origin: '*' } });

// Middleware
app.use(cors());
app.use(express.json());
app.use('/api', apiRoutes);

// Connect to MongoDB
mongoose.connect(process.env.MONGO_URI, {
    useNewUrlParser: true,
    useUnifiedTopology: true,
})
.then(() => console.log('MongoDB connected'))
.catch((err) => console.error(err));

// Handle Socket.IO
handleSocketEvents(io);
// Sample structure to track player scores
let playerScores = {};

socket.on('correctGuess', ({ username }) => {
    if (!playerScores[username]) playerScores[username] = 0;
    playerScores[username] += 10; // Add points for correct guess
    io.to(roomId).emit('updateScores', playerScores); // Emit updated scores
});

// At game end
io.to(roomId).emit('finalScores', playerScores);

// Start Server
const PORT = process.env.PORT || 5000;
server.listen(PORT, () => console.log(`Server running on port ${PORT}`));
