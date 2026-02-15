import React from 'react';
import './StatsSection.css';

function StatsSection() {
  return (
    <section className="stats">
      <div className="container">
        <div className="stats-grid">
          <div className="stat-item">
            <h4>500+</h4>
            <p>Content Pieces</p>
          </div>
          <div className="stat-item">
            <h4>98%</h4>
            <p>Client Satisfaction</p>
          </div>
          <div className="stat-item">
            <h4>24hr</h4>
            <p>Average Delivery</p>
          </div>
          <div className="stat-item">
            <h4>50+</h4>
            <p>Happy Clients</p>
          </div>
        </div>
      </div>
    </section>
  );
}

export default StatsSection;
