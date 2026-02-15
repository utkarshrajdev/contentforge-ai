import React from 'react';
import { toast } from 'react-hot-toast';
import './OutputDisplay.css';

function OutputDisplay({ content }) {
  const handleCopy = () => {
    navigator.clipboard.writeText(content.content);
    toast.success('Content copied to clipboard!');
  };

  const handleDownload = () => {
    const blob = new Blob([content.content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `content-${Date.now()}.txt`;
    a.click();
    URL.revokeObjectURL(url);
    toast.success('Content downloaded!');
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: 'numeric',
      minute: '2-digit',
    });
  };

  return (
    <div className="container">
      <div className="output">
        <div className="output-header">
          <div className="output-title">Generated Content</div>
          <div className="output-actions">
            <button className="btn btn-secondary" onClick={handleCopy}>
              Copy
            </button>
            <button className="btn btn-secondary" onClick={handleDownload}>
              Download
            </button>
          </div>
        </div>

        <div className="output-content">{content.content}</div>

        <div className="output-meta">
          <div className="meta-item">
            <span>⏱️</span>
            <span>{formatDate(content.generated_at)}</span>
          </div>
          <div className="meta-item">
            <span>📊</span>
            <span>{content.word_count} words</span>
          </div>
          <div className="meta-item">
            <span>🎯</span>
            <span>{content.content_type}</span>
          </div>
          <div className="meta-item">
            <span>🤖</span>
            <span>{content.metadata.model}</span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default OutputDisplay;
