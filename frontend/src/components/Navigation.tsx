import { NavLink } from 'react-router-dom';
import './Navigation.css';

function Navigation() {
  return (
    <nav className="main-nav">
      <NavLink 
        to="/library" 
        className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}
      >
        📖 Library
      </NavLink>
      <NavLink 
        to="/explore" 
        className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}
      >
        🔍 Explore
      </NavLink>
      <NavLink 
        to="/search" 
        className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}
      >
        🔎 Search
      </NavLink>
      <NavLink 
        to="/study" 
        className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}
      >
        🎓 Study
      </NavLink>
    </nav>
  );
}

export default Navigation;
