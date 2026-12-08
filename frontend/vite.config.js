import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    proxy: {
      '/api': 'http://localhost:8081',
      '/health': 'http://localhost:8081',
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
    coverage: {
      provider: 'v8',
      include: ['src/**/*.{js,vue}'],
      exclude: ['src/**/*.test.js', 'src/main.js'],
      reporter: ['text', 'json-summary', 'html'],
      thresholds: { lines: 80, statements: 75, functions: 65, branches: 70 },
    },
  },
})

