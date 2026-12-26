import React, { useState, useEffect } from 'react';
import axios from 'axios';

const Addpage = () => {
  const [title, setTitle] = useState('');
  const [author, setAuthor] = useState('');
  const [maxId, setMaxId] = useState(0);

  useEffect(() => {
    const fetchMaxId = async () => {
      try {
        const response = await axios.get('http://localhost:5000/getbooks');
        if (response.data.length > 0) {
          const maxId = Math.max(...response.data.map(book => book.id));
          setMaxId(maxId);
        }
      } catch (error) {
        console.error('Error fetching max id:', error);
      }
    };

    fetchMaxId();
  }, []);
  

  const handleSubmit = async (e) => {
    e.preventDefault();

    const newId = maxId + 1;
    
    try {
      const response = await axios.post('http://localhost:5000/books', {
        id: newId,
        title,
        author
      });
      
      console.log('Book created successfully:', response.data);
    } catch (error) {
      console.error('Error creating book:', error);
    }
  };

  return (
    <div className='w-[100vw] h-[50vh] bg-gray-900 p-4 flex items-center justify-center flex-col'>
      <h2 className='font-bold text-white text-2xl mb-6'>Add a New Book</h2>
      <form onSubmit={handleSubmit}>
        <div>
          <input 
          className='block mb-4 w-full p-2 text-gray-900 border border-gray-300 rounded-lg bg-gray-50 text-xs focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:placeholder-gray-400 dark:text-white dark:focus:ring-blue-500 dark:focus:border-blue-500'
            type="text" 
            placeholder='title'
            id="title" 
            value={title} 
            onChange={(e) => setTitle(e.target.value)} 
            required 
          />
        </div>
        <div>
          <input 
          className='block mb-4 w-full p-2 text-gray-900 border border-gray-300 rounded-lg bg-gray-50 text-xs focus:ring-blue-500 focus:border-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:placeholder-gray-400 dark:text-white dark:focus:ring-blue-500 dark:focus:border-blue-500'
          placeholder='author'
            type="text" 
            id="author" 
            value={author} 
            onChange={(e) => setAuthor(e.target.value)} 
            required 
          />
        </div>
        <button className='text-gray-900 bg-white border border-gray-300 focus:outline-none hover:bg-gray-100 focus:ring-4 focus:ring-gray-100 font-medium rounded-full text-sm px-5 py-2.5 me-2 mb-2 dark:bg-gray-800 dark:text-white dark:border-gray-600 dark:hover:bg-gray-700 dark:hover:border-gray-600 dark:focus:ring-gray-700' type="submit">Create Book</button>
      </form>
    </div>
  );
};

export default Addpage;
