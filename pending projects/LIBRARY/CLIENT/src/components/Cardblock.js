import React, { useEffect, useState } from 'react';
import axios from 'axios';

function Cardblock() {
  const [books, setBooks] = useState([]);
  const [updateId, setUpdateId] = useState(null);
  const [title, setTitle] = useState('');
  const [author, setAuthor] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleRemoveBook = async (id) => {
    try {
      await axios.delete(`http://localhost:5001/books/${id}`);
      setBooks(books.filter(book => book.id !== id));
    } catch (error) {
      console.error('Error removing book:', error);
    }
  };

  const handleUpdateBook = async (id) => {
    try {
      const response = await axios.put(`http://localhost:5001/books/${id}`, {
        title,
        author
      });
      console.log('Book updated successfully:', response.data);
      setUpdateId(null);
    } catch (error) {
      console.error('Error updating book:', error);
      setError('Error updating book. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await axios.get('http://localhost:5001/getbooks/');
        setBooks(response.data);
      } catch (error) {
        console.error('Error fetching data:', error);
      }
    };
    fetchData();
  }, [updateId]);

  const handleEdit = (id, title, author) => {
    setUpdateId(id);
    setTitle(title);
    setAuthor(author);
  };

  return (
    <div className='grid grid-cols-2 sm:grid-cols-3 p-4 gap-4 dark:bg-gray-800'>
      {books.map(book => {
        const { id, title: bookTitle, author: bookAuthor } = book;
        const isEditing = id === updateId;

        return (
          <div key={id} className="block max-w-sm p-6 bg-white border border-gray-200 rounded-lg shadow hover:bg-gray-800 dark:bg-gray-800 dark:border-gray-700">
            {isEditing ? (
              <form onSubmit={() => handleUpdateBook(id)}>
                <input
                  className='block mb-4 w-full p-2 text-gray-900 border border-gray-300 rounded-lg bg-gray-50 text-xs focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:placeholder-gray-400 dark:text-white dark:focus:ring-blue-500 dark:focus:border-blue-500'
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  required
                />
                <input
                  className='block mb-4 w-full p-2 text-gray-900 border border-gray-300 rounded-lg bg-gray-50 text-xs focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:placeholder-gray-400 dark:text-white dark:focus:ring-blue-500 dark:focus:border-blue-500'
                  type="text"
                  value={author}
                  onChange={(e) => setAuthor(e.target.value)}
                  required
                />
                <button
                  className='text-gray-900 bg-white border border-gray-300 focus:outline-none hover:bg-gray-100 focus:ring-4 focus:ring-gray-100 font-medium rounded-full text-sm px-5 py-2.5 me-2 mb-2 dark:bg-gray-800 dark:text-white dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-gray-600 dark:focus:ring-gray-700'
                  type="submit"
                  disabled={isLoading}
                >
                  {isLoading ? 'Updating...' : 'Update'}
                </button>
              </form>
            ) : (
              <>
                <h5 className="mb-2 text-2xl font-bold tracking-tight text-gray-900 dark:text-white">{bookTitle}</h5>
                <p className="font-normal mb-6 text-gray-700 dark:text-gray-400">{bookAuthor}</p>
                <div className='flex justify-items items-center h-[50px] w-auto'>
                  <button
                    className='text-gray-900 bg-red-500 border border-gray-300 focus:outline-none hover:bg-gray-100 focus:ring-4 focus:ring-gray-100 font-medium rounded-full text-sm px-3 py-2 me-2 mb-2 dark:bg-red-500 dark:text-white dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-gray-600 dark:focus:ring-gray-700'
                    onClick={() => handleRemoveBook(id)}
                  >
                    Remove
                  </button>
                  <button
                    className='text-gray-900 bg-white border border-gray-300 focus:outline-none hover:bg-gray-100 focus:ring-4 focus:ring-gray-100 font-medium rounded-full text-sm px-3 py-2 me-2 mb-2 dark:bg-gray-800 dark:text-white dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-gray-600 dark:focus:ring-gray-700'
                    onClick={() => handleEdit(id, bookTitle, bookAuthor)}
                  >
                    Edit
                  </button>
                </div>
              </>
            )}
          </div>
        );
      })}
    </div>
  );
}

export default Cardblock;
