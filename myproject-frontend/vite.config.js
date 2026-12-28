import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Django serves the finished site from /static/. While developing, Vite passes API calls to Django.
export default defineConfig(({ command }) => ({
  plugins: [react()],
  base: command === 'build' ? '/static/' : '/',
  server: { proxy: { '/api': 'http://127.0.0.1:8000' } },
}))
