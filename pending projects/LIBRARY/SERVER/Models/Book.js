
const mongoose = require('mongoose');


const BookSchema = new mongoose.Schema({
  id: {
    type: Number,
    required: true,
    unique: true, 
  },
  title: {
    type: String,
    required: true,
    minlength: 1,
    maxlength: 100, 
  },
  author: {
    type: String,
    required: true,
    minlength: 1,
    maxlength: 100, 
  },
});


const Book = mongoose.model('Book', BookSchema);


module.exports = Book;