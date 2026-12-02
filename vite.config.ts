import { defineConfig } from 'vite';

// base relativa: el sitio funciona en cualquier subruta (GitHub Pages, previsualizaciones por rama)
// modo "single": todo en un único HTML (vista previa compartible; ver scripts/build-single.mjs)
export default defineConfig(({ mode }) => ({
  base: './',
  build: mode === 'single'
    ? {
        target: 'es2022', outDir: 'dist-single', assetsInlineLimit: () => true, cssCodeSplit: false,
        modulePreload: false, chunkSizeWarningLimit: 4000,
        rollupOptions: { output: { inlineDynamicImports: true } },
      }
    : { target: 'es2022', chunkSizeWarningLimit: 900 },
}));
