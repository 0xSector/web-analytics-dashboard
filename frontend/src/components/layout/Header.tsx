import { Link, useLocation } from 'react-router-dom';

const NAV_ITEMS = [
  { path: '/', label: 'Dashboard' },
  { path: '/mentions', label: 'Mentions' },
  { path: '/backlinks', label: 'Backlinks' },
  { path: '/collection', label: 'Collection' },
];

export default function Header() {
  const location = useLocation();

  return (
    <header className="bg-visa-navy text-white shadow-lg">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link to="/" className="flex items-center space-x-2">
            <span className="text-visa-gold font-bold text-xl">VISA</span>
            <span className="text-white font-semibold">Web Analytics</span>
          </Link>
          <nav className="flex space-x-1">
            {NAV_ITEMS.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`px-3 py-2 rounded-md text-sm font-medium transition-colors ${
                  location.pathname === item.path
                    ? 'bg-visa-navy-light text-visa-gold'
                    : 'text-gray-300 hover:bg-visa-navy-light hover:text-white'
                }`}
              >
                {item.label}
              </Link>
            ))}
          </nav>
        </div>
      </div>
    </header>
  );
}
