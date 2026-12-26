const mongoose = require('mongoose');

const UserProfileSchema = new mongoose.Schema({
  name: { type: String, required: true },
  email: { type: String, required: true },
  dob: { type: String, required: true },
  country_code: { type: String, required: true }
});

module.exports = mongoose.model('UserProfile', UserProfileSchema);
