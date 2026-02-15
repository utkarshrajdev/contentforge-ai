import React from 'react';
import './PricingSection.css';

function PricingSection() {
  return (
    <section className="pricing">
      <div className="container">
        <h2>Pricing Plans</h2>
        <div className="pricing-grid">
          <div className="pricing-card">
            <h3>Pay Per Project</h3>
            <div className="pricing-price">$50+</div>
            <div className="pricing-period">Per piece of content</div>
            <ul className="pricing-features">
              <li>Single content piece</li>
              <li>1 round of revisions</li>
              <li>48-hour delivery</li>
              <li>Basic SEO optimization</li>
            </ul>
            <button className="btn btn-full">Get Started</button>
          </div>

          <div className="pricing-card featured">
            <div className="pricing-badge">Most Popular</div>
            <h3>Content Package</h3>
            <div className="pricing-price">$800</div>
            <div className="pricing-period">Per month</div>
            <ul className="pricing-features">
              <li>8 content pieces/month</li>
              <li>Unlimited revisions</li>
              <li>24-hour delivery</li>
              <li>Advanced SEO optimization</li>
              <li>Content strategy consultation</li>
            </ul>
            <button className="btn btn-full">Get Started</button>
          </div>

          <div className="pricing-card">
            <h3>Enterprise Retainer</h3>
            <div className="pricing-price">$3k+</div>
            <div className="pricing-period">Per month</div>
            <ul className="pricing-features">
              <li>Unlimited content</li>
              <li>Dedicated content strategist</li>
              <li>Same-day delivery</li>
              <li>Full content marketing suite</li>
              <li>Performance analytics</li>
            </ul>
            <button className="btn btn-full">Contact Sales</button>
          </div>
        </div>
      </div>
    </section>
  );
}

export default PricingSection;
