import React from 'react';
import Navbar from './components/Navbar';
import Cardblock from './components/Cardblock';
import Addpage from './pages/Addpage';

export const Main = () => {
  return (
    <div>
        <Navbar/>
        <Addpage/>
        <Cardblock/>
    </div>
  )
}
