import axios from 'axios';

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const getNotes = () => apiClient.get('/notes');
export const getNote = (title) => apiClient.get(`/notes/${title}`);
export const createNote = (note) => apiClient.post('/notes', note);
export const updateNote = (title, content) => apiClient.put(`/notes/${title}`, { content });
export const deleteNote = (title) => apiClient.delete(`/notes/${title}`);
export const getDailyNote = () => apiClient.get('/notes/daily');
export const getBacklinks = (title) => apiClient.get(`/notes/${title}/backlinks`);

export const getTasks = () => apiClient.get('/tasks');
export const updateTaskStatus = (taskId, data) => apiClient.put(`/tasks/${taskId}`, data);