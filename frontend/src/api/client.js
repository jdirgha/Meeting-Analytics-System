import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 600000, // 10 minutes for upload/processing
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token if needed in the future
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response) {
      console.error('API Error:', error.response.data);
    } else if (error.request) {
      console.error('Network Error:', error.request);
    } else {
      console.error('Error:', error.message);
    }
    return Promise.reject(error);
  }
);

// API methods
export const meetingApi = {
  // Get all meetings
  getMeetings: async (limit = 100, offset = 0) => {
    const response = await apiClient.get('/meetings', {
      params: { limit, offset },
    });
    return response.data;
  },

  // Get meeting by ID
  getMeeting: async (id) => {
    const response = await apiClient.get(`/meetings/${id}`);
    return response.data;
  },

  // Upload audio file
  uploadMeeting: async (file, title, language = null) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', title);
    if (language) {
      formData.append('language', language);
    }

    const response = await apiClient.post('/meetings/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Delete meeting
  deleteMeeting: async (id) => {
    const response = await apiClient.delete(`/meetings/${id}`);
    return response.data;
  },

  // Search meetings
  searchMeetings: async (query, limit = 50) => {
    const response = await apiClient.get(`/meetings/search/${query}`, {
      params: { limit },
    });
    return response.data;
  },

  // Reanalyze meeting
  reanalyzeMeeting: async (id) => {
    const response = await apiClient.post(`/meetings/${id}/reanalyze`);
    return response.data;
  },
};

// WebSocket connection helper
export const createWebSocket = (meetingId) => {
  const wsUrl = `ws://localhost:8000/ws/transcribe/${meetingId}`;
  return new WebSocket(wsUrl);
};

export default apiClient;

