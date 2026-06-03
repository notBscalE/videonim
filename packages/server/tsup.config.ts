import { defineConfig } from 'tsup'

export default defineConfig({
  // index.ts = runnable server / CLI bin; app.ts = library export (createApp).
  entry: ['src/index.ts', 'src/app.ts'],
  format: ['esm'],
  target: 'node20',
  dts: true,
  clean: true,
  sourcemap: false,
  // Bundle the in-repo workspace libs into the server output so the runtime
  // image stays self-contained (they're devDependencies, not installed at
  // runtime). They're still published to Fly as standalone artifacts.
  noExternal: ['@videonim/x-url', '@videonim/contracts'],
})
