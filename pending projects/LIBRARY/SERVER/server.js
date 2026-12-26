const express = require('express');
const mongoose = require('mongoose');
const bodyParser = require('body-parser');
const Book = require('./Models/Book');
const cors = require('cors');
const app = express();

app.use(bodyParser.json());


const corsOptions = {
  origin: 'http://localhost:3000',
  optionsSuccessStatus: 200 
};

app.use(cors(corsOptions));


const db = "mongodb+srv://katarisreelasya25:7981933042@cluster0.fh2e3no.mongodb.net/books";


mongoose
  .connect(db)
  .then(() => {
    console.log("MongoDB connected successfully");
  })
  .catch((err) => console.log(err));

  

//get all books
  app.get("/getbooks", async (req, res) => {
    const books = await Book.find();
    res.json(books);
  });


//get book by id
  app.get("/books/:id", async (req, res) => {

    const id = req.params.id;
    const book = await Book.findOne({ id });

    if (book) {
      res.json(book);
    } else {
      res.status(404).send("Book not found");
    }
  });

//update book
app.put("/books/:id", async (req, res) => {
    const id = req.params.id;
    const updatedBook = req.body;
  
    try {
      const book = await Book.findOneAndUpdate({id}, updatedBook, { new: true });
      if (book) {
        res.json(book);
      } else {
        res.status(404).send("Book not found");
      }
    } catch (err) {
      res.status(400).json(err);
    }
  });

//delete book
  app.delete("/books/:id", async (req, res) => {
    const id = req.params.id;
    try {
      const result = await Book.deleteOne({ id });
      if (result.deletedCount === 1) {
        res.status(200).send("Book deleted");
      } else {
        res.status(404).send("Book not found");
      }
    } catch (err) {
      res.status(400).json(err);
    }
  });

//create book
  app.post("/books", async (req, res) => {
    const newBook = new Book(req.body);
    try {
      await newBook.save();
      res.status(201).json(newBook);
    } catch (err) {
      res.status(400).json(err);
    }
  });


const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
    console.log(`Server is running on http://localhost:${PORT}`);
});