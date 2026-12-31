// frontend/src/config.ts
// Reads VITE_API_URL when configured (e.g., in .env or Vercel), falling back to your production Render backend

const rawApiBase =
  (import.meta.env.VITE_API_URL as string | undefined)?.trim() ||
  'https://chronoorgan-net-backend.onrender.com';

export const API_BASE = rawApiBase.replace(/\/+$/, '');
export const WS_BASE = API_BASE.replace(/^http/, 'ws');