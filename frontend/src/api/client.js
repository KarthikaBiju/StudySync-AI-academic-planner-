import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('studysync_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      if (!window.location.pathname.startsWith('/auth') && window.location.pathname !== '/') {
        localStorage.removeItem('studysync_token');
        window.location.href = '/auth';
      }
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
};

export const profileApi = {
  getProfile: () => api.get('/profile'),
  updateProfile: (data) => api.put('/profile', data),
  getPreferences: () => api.get('/preferences'),
  updatePreferences: (data) => api.put('/preferences', data),
};

export const subjectsApi = {
  list: () => api.get('/subjects'),
  create: (data) => api.post('/subjects', data),
  update: (id, data) => api.put(`/subjects/${id}`, data),
  delete: (id) => api.delete(`/subjects/${id}`),
  createTopic: (subId, data) => api.post(`/subjects/${subId}/topics`, data),
  updateTopic: (topicId, data) => api.put(`/topics/${topicId}`, data),
  deleteTopic: (topicId) => api.delete(`/topics/${topicId}`),
};

export const availabilityApi = {
  list: () => api.get('/availability'),
  create: (data) => api.post('/availability', data),
  update: (id, data) => api.put(`/availability/${id}`, data),
  delete: (id) => api.delete(`/availability/${id}`),
};

export const assignmentsApi = {
  list: (status) => api.get('/assignments', { params: { status } }),
  create: (data) => api.post('/assignments', data),
  update: (id, data) => api.put(`/assignments/${id}`, data),
  delete: (id) => api.delete(`/assignments/${id}`),
};

export const examsApi = {
  list: () => api.get('/examinations'),
  create: (data) => api.post('/examinations', data),
  update: (id, data) => api.put(`/examinations/${id}`, data),
  delete: (id) => api.delete(`/examinations/${id}`),
};

export const timetableApi = {
  generate: (data) => api.post('/timetables/generate', data),
  getActive: () => api.get('/timetables/active'),
  list: () => api.get('/timetables'),
  getSessions: (params) => api.get('/sessions', { params }),
  updateSession: (id, data) => api.put(`/sessions/${id}`, data),
};

export const rescheduleApi = {
  detectMissed: () => api.get('/reschedule/detect-missed'),
  proposeMissed: (sessionId) => api.post('/reschedule/propose-missed', { session_id: sessionId }),
  proposeTask: (assignmentId) => api.post('/reschedule/propose-task', { assignment_id: assignmentId }),
  confirm: (proposal) => api.post('/reschedule/confirm', proposal),
};

export const revisionsApi = {
  list: () => api.get('/revisions'),
  getDue: () => api.get('/revisions/due'),
  log: (data) => api.post('/revisions/log', data),
};

export const notificationsApi = {
  list: () => api.get('/notifications'),
  markRead: (id) => api.put(`/notifications/${id}/read`),
  markAllRead: () => api.put('/notifications/read-all'),
  check: () => api.post('/notifications/check'),
};

export const analyticsApi = {
  getDashboard: () => api.get('/analytics/dashboard'),
  getRecommendations: () => api.get('/recommendations'),
};

export const assistantApi = {
  chat: (message) => api.post('/assistant/chat', { message }),
};

export const logsApi = {
  list: () => api.get('/logs'),
  create: (data) => api.post('/logs', data),
  listGoals: () => api.get('/goals'),
  createGoal: (data) => api.post('/goals', data),
  deleteGoal: (id) => api.delete(`/goals/${id}`),
};

export default api;
