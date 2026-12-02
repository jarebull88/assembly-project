import { defineConfig } from 'vite';

// modo "single": todo en un único HTML (vista previa compartible; ver scripts/build-single.mjs)
// web publicada: rutas absolutas desde la raíz del dominio (páginas en /es/montaje/…/)
export default defineConfig(({ mode }) => ({
  base: mode === 'single' ? './' : '/',
  build: mode === 'single'
    ? {
        target: 'es2022', outDir: 'dist-single', assetsInlineLimit: () => true, cssCodeSplit: false,
        modulePreload: false, chunkSizeWarningLimit: 4000,
        rollupOptions: { output: { inlineDynamicImports: true } },
      }
    : { target: 'es2022', chunkSizeWarningLimit: 900 },
}));
