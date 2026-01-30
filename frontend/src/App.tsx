import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Header from './components/layout/Header';
import Dashboard from './pages/Dashboard';
import Mentions from './pages/Mentions';
import Backlinks from './pages/Backlinks';
import Collection from './pages/Collection';

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-visa-bg">
        <Header />
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/mentions" element={<Mentions />} />
          <Route path="/backlinks" element={<Backlinks />} />
          <Route path="/collection" element={<Collection />} />
        </Routes>
      </div>
    </BrowserRouter>
  );
}
