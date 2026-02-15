import React from 'react';
import './Hero.css';

function Hero() {
  return (
    <section className="hero">
      <div className="container">
        <h1>
          Professional Content.<br />
          <span className="gradient-text">AI-Powered.</span>
        </h1>
        <p className="subtitle">
          Generate high-quality blog posts, social media content, product descriptions, 
          and marketing emails in seconds. Powered by Claude AI.
        </p>
      </div>
    </section>
  );
}

export default Hero;
