import { ReactNode } from 'react';
import Navigation from './Navigation';
import HealthIndicator from './HealthIndicator';
import './Layout.css';

interface LayoutProps {
  children: ReactNode;
}

function Layout({ children }: LayoutProps) {
  return (
    <div className="app-container">
      <header className="app-header">
        <div className="header-content">
          <h1 className="app-title">📚 ResearchMate AI</h1>
          <HealthIndicator />
        </div>
        <Navigation />
      </header>
      <main className="main-content">
        {children}
      </main>
      <footer className="app-footer">
        <p>ResearchMate AI - Educational AI/ML Learning Project</p>
        <p className="footer-note">Stage 1: Basic infrastructure implemented</p>
      </footer>
    </div>
  );
}

export default Layout;
