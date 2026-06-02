import { defineConfig } from 'tsup'

export default defineConfig({
  // index.ts = runnable server / CLI bin; app.ts = library export (createApp).
  entry: ['src/index.ts', 'src/app.ts'],
  format: ['esm'],
  target: 'node20',
  dts: true,
  clean: true,
  sourcemap: false,
})
