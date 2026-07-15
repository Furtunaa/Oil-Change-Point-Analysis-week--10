import axios from 'axios';

// Use relative URL paths because Vite proxy will route /api and /ping to the Flask backend
const api = axios.create({
  baseURL: '',
  headers: {
    'Content-Type': 'application/json',
  },
});

export default api;
