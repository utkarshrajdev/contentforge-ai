import React from 'react';
import './ServiceGrid.css';

const serviceIcons = {
  blog: '📝',
  social: '📱',
  product: '🛍️',
  email: '✉️',
  landing: '🚀',
  ad: '📢',
  script: '🎬',
  newsletter: '📰',
};

function ServiceGrid({ services, selectedService, onServiceSelect }) {
  return (
    <section className="services">
      <div className="container">
        <div className="service-grid">
          {services.map((service) => (
            <div
              key={service.id}
              className={`service-card ${selectedService === service.id ? 'active' : ''}`}
              onClick={() => onServiceSelect(service.id)}
            >
              <div className="service-icon">{serviceIcons[service.id] || '📄'}</div>
              <h3>{service.name}</h3>
              <p>{service.description}</p>
              <div className="service-meta">
                <span className="service-length">{service.typical_length}</span>
                <span className="service-price">{service.price_range}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export default ServiceGrid;
