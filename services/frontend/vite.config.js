import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// For local `npm run dev`, proxy /api to the backend so the dev server behaves
// like the nginx production setup. In containers, nginx does the proxying.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
})
