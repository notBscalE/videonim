import { defineConfig } from 'vitest/config'

export default defineConfig({
  test: {
    environment: 'node',
    include: ['test/**/*.test.ts'],
    // API tests share a single MySQL pool; run serially to keep them simple.
    fileParallelism: false,
    hookTimeout: 30000,
    testTimeout: 30000,
  },
})
