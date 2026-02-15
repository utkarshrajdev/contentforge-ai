import React from 'react';
import './LoadingOverlay.css';

function LoadingOverlay({ isVisible }) {
  if (!isVisible) return null;

  return (
    <div className="loading-overlay">
      <div className="loading-content">
        <div className="loading-spinner"></div>
        <div className="loading-text">Generating your content...</div>
      </div>
    </div>
  );
}

export default LoadingOverlay;
