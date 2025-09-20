import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    tailwindcss(),
    react()
  ],
  server: {
    proxy: {
      // Forward /api requests to backend and KEEP the /api prefix,
      // since your backend serves /api/predictions.
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        // DO NOT rewrite — keep the /api prefix so /api/predictions -> http://127.0.0.1:8000/api/predictions
        // rewrite: (path) => path.replace(/^\/api/, '')
      }
    }
  }
})
