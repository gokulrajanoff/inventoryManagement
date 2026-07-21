// Base API URL - set VITE_API_URL env variable for production/deployment
// Example: VITE_API_URL=https://api.example.com
const BASE_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8001').replace(/\/+$/, '');

export const API_URL = `${BASE_URL}/items`;
export const AUTH_API_URL = `${BASE_URL}/auth`;
