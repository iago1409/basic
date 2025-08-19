import axios from 'axios';

// Force the correct backend URL for production
const BACKEND_URL = 'https://20479e27-2be0-42dd-a93d-5ceadb968935.preview.emergentagent.com';
const API_BASE_URL = `${BACKEND_URL}/api`;

console.log('Backend URL configured:', BACKEND_URL);
console.log('API Base URL:', API_BASE_URL);

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 second timeout
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.code === 'ERR_NETWORK' || error.message === 'Network Error') {
      console.warn('Network error - API might be unavailable:', error.config?.url);
    } else {
      console.error('API Error:', error);
    }
    return Promise.reject(error);
  }
);

// API functions
export const apiService = {
  // Health check
  health: () => api.get('/health'),

  // Worker management
  getWorkers: (params = {}) => api.get('/workers', { params }),
  getWorker: (id) => api.get(`/workers/${id}`),
  getWorkerByCpf: (cpf) => api.get(`/workers/cpf/${cpf}`),
  createWorker: (data) => api.post('/workers', data),
  updateWorker: (id, data) => api.put(`/workers/${id}`, data),
  deleteWorker: (id) => api.delete(`/workers/${id}`),

  // Event generation
  generateS2500Event: (workerId) => api.post(`/events/generate-s2500/${workerId}`),
  generateS2501Event: (workerId) => api.post(`/events/generate-s2501/${workerId}`),
  signEvent: (eventId) => api.post(`/events/sign/${eventId}`),
  getEvents: (params = {}) => api.get('/events', { params }),
  getEvent: (eventId) => api.get(`/events/${eventId}`),
  getEventXmlContent: (eventId) => api.get(`/events/${eventId}/xml-content`),

  // XML File Management
  saveEventXml: (eventId) => api.post(`/events/${eventId}/save-xml`),
  getWorkerXmlFiles: (workerId) => api.get(`/events/files/${workerId}`),
  downloadXmlFile: (eventId) => api.get(`/events/files/${eventId}/download`, { responseType: 'blob' }),
  downloadXsdFile: (eventId) => api.get(`/events/files/${eventId}/download-xsd`, { responseType: 'blob' }),
  deleteXmlFile: (eventId) => api.delete(`/events/files/${eventId}`),
  signXmlFile: (eventId) => api.post(`/events/files/${eventId}/sign`),
  sendXsdFile: (eventId) => api.post(`/events/files/${eventId}/send`),

  // Batch processing
  sendBatch: (eventIds) => api.post('/events/send-batch', eventIds),
  getBatchStatus: (protocolNumber) => api.get(`/events/status/${protocolNumber}`),
  getBatches: (params = {}) => api.get('/batches', { params }),

  // Query functionality
  queryWorkerEsocial: (cpf) => api.get(`/workers/query-esocial/${cpf}`),
  getQueries: (params = {}) => api.get('/queries', { params }),
};

export default api;