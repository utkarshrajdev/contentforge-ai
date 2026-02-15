import React from 'react';
import './Header.css';

function Header() {
  return (
    <header className="header">
      <div className="container">
        <div className="header-content">
          <div className="logo">
            Content<span>Forge</span>
          </div>
          <div className="status">
            <div className="status-dot"></div>
            <span>AI ENGINE READY</span>
          </div>
        </div>
      </div>
    </header>
  );
}

export default Header;
