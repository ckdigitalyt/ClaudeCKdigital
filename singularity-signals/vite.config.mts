import { defineConfig } from 'vitest/config';
import preact from '@preact/preset-vite';
import { resolve } from 'node:path';

export default defineConfig({
  plugins: [preact()],
  build: {
    target: 'es2020',
    sourcemap: false,
    rollupOptions: {
      input: { main: resolve(import.meta.dirname, 'index.html'), login: resolve(import.meta.dirname, 'login.html') },
    },
  },
  test: {
    include: ['tests/unit/**/*.test.ts'],
    environment: 'node',
    coverage: {
      provider: 'v8',
      include: ['src/lib/**', 'src/server/**', 'config/**'],
      reporter: ['text-summary', 'text'],
      thresholds: { 'src/lib/**': { lines: 90, functions: 90, branches: 85, statements: 90 } },
    },
  },
});
