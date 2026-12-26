const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const UserProfile = require('./models/UserProfile');

const app = express();
app.use(express.json());
app.use(cors());

// MongoDB connection
const mongoURI = 'mongodb+srv://katarisreelasya25:katarisreelasya25@led.l1pqrkk.mongodb.net/';
mongoose.connect(mongoURI, { useNewUrlParser: true, useUnifiedTopology: true })
  .then(() => console.log('Connected to MongoDB'))
  .catch(err => console.error('MongoDB connection error:', err));

// Route to handle form submission
app.post('/submit', async (req, res) => {
  try {
    const { name, email, dob, country_code } = req.body;

    // Validate required fields
    if (!name || !email || !dob || !country_code) {
      return res.status(400).json({ error: 'All fields are required.' });
    }

    const profile = new UserProfile({ name, email, dob, country_code });
    await profile.save();
    res.status(201).json({ message: 'Profile saved successfully' });
  } catch (error) {
    res.status(400).json({ error: error.message });
  }
});

// Route to get profile data by email
app.get('/profile/:email', async (req, res) => {
  try {
    const profile = await UserProfile.findOne({ email: req.params.email });
    if (!profile) return res.status(404).json({ error: 'Profile not found' });
    res.json(profile);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

const PORT = 5000;
app.listen(PORT, () => console.log(`Server running on port ${PORT}`));
