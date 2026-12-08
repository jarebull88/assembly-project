import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { defineConfig, type Plugin } from 'vite';

/**
 * Índice mínimo de referencias → carpeta de producto (virtual:product-index). Permite abrir una guía sin
 * descargar los demás productos: cada producto y sus textos son un archivo aparte (src/app/products.ts).
 */
function productIndex(): Plugin {
  const id = 'virtual:product-index';
  return {
    name: 'product-index',
    resolveId: s => (s === id ? '\0' + id : undefined),
    load(s) {
      if (s !== '\0' + id) return;
      const index: Record<string, string> = {};
      for (const folder of readdirSync('products')) {
        let p: { reference: string; variants?: { reference: string }[] };
        try { p = JSON.parse(readFileSync(join('products', folder, 'product.json'), 'utf8')); } catch { continue; }
        for (const r of [p.reference, ...(p.variants ?? []).map(v => v.reference)]) index[r] = folder;
      }
      return `export default ${JSON.stringify(index)};`;
    },
  };
}

// modo "single": todo en un único HTML (vista previa compartible; ver scripts/build-single.mjs)
// web publicada: rutas absolutas desde la raíz del dominio (páginas en /es/montaje/…/)
export default defineConfig(({ mode }) => ({
  base: mode === 'single' ? './' : '/',
  plugins: [productIndex()],
  build: mode === 'single'
    ? {
        target: 'es2022', outDir: 'dist-single', assetsInlineLimit: () => true, cssCodeSplit: false,
        modulePreload: false, chunkSizeWarningLimit: 4000,
        rollupOptions: { output: { inlineDynamicImports: true } },
      }
    : { target: 'es2022', chunkSizeWarningLimit: 900 },
}));
