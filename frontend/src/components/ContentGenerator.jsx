import React, { useState, useEffect } from 'react';
import './ContentGenerator.css';

function ContentGenerator({ selectedService, onGenerate, contentTypes }) {
  const [formData, setFormData] = useState({
    contentType: '',
    topic: '',
    tone: 'professional',
    audience: '',
    keywords: '',
    details: '',
    wordCount: '',
  });

  useEffect(() => {
    if (selectedService) {
      setFormData(prev => ({ ...prev, contentType: selectedService }));
    }
  }, [selectedService]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onGenerate(formData);
  };

  return (
    <div className="container">
      <div className="generator">
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="contentType">Content Type</label>
            <select
              id="contentType"
              name="contentType"
              value={formData.contentType}
              onChange={handleChange}
              required
            >
              <option value="">Select a content type...</option>
              {contentTypes.map(type => (
                <option key={type.id} value={type.id}>
                  {type.name} - {type.typical_length}
                </option>
              ))}
            </select>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="topic">Topic / Product</label>
              <input
                type="text"
                id="topic"
                name="topic"
                value={formData.topic}
                onChange={handleChange}
                placeholder="e.g., AI productivity tools"
                required
              />
            </div>
            <div className="form-group">
              <label htmlFor="tone">Tone & Style</label>
              <select
                id="tone"
                name="tone"
                value={formData.tone}
                onChange={handleChange}
                required
              >
                <option value="professional">Professional</option>
                <option value="casual">Casual & Friendly</option>
                <option value="persuasive">Persuasive</option>
                <option value="informative">Informative</option>
                <option value="creative">Creative & Bold</option>
              </select>
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="audience">Target Audience</label>
              <input
                type="text"
                id="audience"
                name="audience"
                value={formData.audience}
                onChange={handleChange}
                placeholder="e.g., Small business owners"
              />
            </div>
            <div className="form-group">
              <label htmlFor="wordCount">Word Count (optional)</label>
              <input
                type="number"
                id="wordCount"
                name="wordCount"
                value={formData.wordCount}
                onChange={handleChange}
                placeholder="e.g., 1000"
                min="50"
                max="5000"
              />
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="keywords">Keywords (optional)</label>
            <input
              type="text"
              id="keywords"
              name="keywords"
              value={formData.keywords}
              onChange={handleChange}
              placeholder="Separate with commas"
            />
          </div>

          <div className="form-group">
            <label htmlFor="details">Additional Details</label>
            <textarea
              id="details"
              name="details"
              value={formData.details}
              onChange={handleChange}
              placeholder="Any specific points, features, or requirements..."
            />
          </div>

          <button type="submit" className="btn btn-full">
            Generate Content
          </button>
        </form>
      </div>
    </div>
  );
}

export default ContentGenerator;
