import { defineConfig } from 'vite';

// base relativa: el sitio funciona en cualquier subruta (GitHub Pages, previsualizaciones por rama)
export default defineConfig({
  base: './',
  build: { target: 'es2022', chunkSizeWarningLimit: 900 },
});
