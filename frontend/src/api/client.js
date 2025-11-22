import axios from 'axios';

// Dynamically construct API URL based on current host
// If running on localhost:3000, connect to localhost:5000
// Otherwise, connect to the backend at port 5000 on the same host
const API_BASE_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
  ? 'http://localhost:5000/api'
  : `http://${window.location.hostname}:5000/api`;

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
    console.log(`[API] Sending request with Authorization header, token starts with: ${token.substring(0, 20)}...`);
  } else {
    console.warn('[API] No token found in localStorage');
  }
  return config;
});

// Auth API
export const authAPI = {
  register: (username, email, password) =>
    api.post('/auth/register', { username, email, password }),
  login: (email, password) =>
    api.post('/auth/login', { email, password }),
  getCurrentUser: () =>
    api.get('/auth/me'),
  logout: () =>
    api.post('/auth/logout'),
};

// Chat API
export const chatAPI = {
  sendMessage: (message, sessionId, stream = false, model = 'gpt-3.5-turbo') =>
    api.post('/chat/send', { message, session_id: sessionId, stream, model }, {
      ...(stream && { responseType: 'stream' }),
    }),
  sendMusicMessage: (message, sessionId) =>
    api.post('/chat/send-music', { message, session_id: sessionId }),
  sendAgentMessage: (message, sessionId) =>
    api.post('/chat/send-agent', { message, session_id: sessionId }),
  getHistory: (sessionId) =>
    api.get(`/chat/history/${sessionId}`),
  getSessions: () =>
    api.get('/chat/sessions'),
  clearHistory: () =>
    api.delete('/chat/clear'),
  getAvailableModels: () =>
    api.get('/chat/models'),
  getTokenInfo: () =>
    api.get('/chat/token-info'),
  generateSpeech: (text, voice = 'alloy', model = 'tts-1', format = 'opus') =>
    api.post('/chat/speak', { text, voice, model, format }, {
      responseType: 'blob',
    }),
  generateTTSFromInput: (message, sessionId, voice = 'alloy', ttsModel = 'tts-1') =>
    api.post('/chat/send-tts', { message, session_id: sessionId, voice, tts_model: ttsModel }, {
      responseType: 'blob',
    }),
};

// Settings API
export const settingsAPI = {
  getApiConfig: () =>
    api.get('/settings/api-config'),
  updateApiConfig: (useDefaultApi, apiKey, baseUrl, model, voiceChoice, voiceFilesPath) =>
    api.put('/settings/api-config', {
      use_default_api: useDefaultApi,
      api_key: apiKey,
      base_url: baseUrl,
      model: model,
      voice_choice: voiceChoice,
      voice_files_path: voiceFilesPath,
    }),
  getProfile: () =>
    api.get('/settings/profile'),
  updateProfile: (email) =>
    api.put('/settings/profile', { email }),
};

export default api;
