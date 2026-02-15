const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
    this.name = 'ApiError';
  }
}

async function handleResponse(response) {
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'An error occurred' }));
    throw new ApiError(error.detail || 'Request failed', response.status);
  }
  return response.json();
}

export async function generateContent(data) {
  const response = await fetch(`${API_BASE_URL}/api/v1/generate`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      content_type: data.contentType,
      topic: data.topic,
      tone: data.tone,
      audience: data.audience || null,
      keywords: data.keywords || null,
      details: data.details || null,
      word_count: data.wordCount || null,
    }),
  });

  return handleResponse(response);
}

export async function getContentTypes() {
  const response = await fetch(`${API_BASE_URL}/api/v1/content-types`);
  return handleResponse(response);
}

export async function getStats() {
  const response = await fetch(`${API_BASE_URL}/api/v1/stats`);
  return handleResponse(response);
}

export async function healthCheck() {
  const response = await fetch(`${API_BASE_URL}/health`);
  return handleResponse(response);
}

export default {
  generateContent,
  getContentTypes,
  getStats,
  healthCheck,
};
