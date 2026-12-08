declare module 'virtual:product-index' {
  /** referencia (principal o de un acabado) → carpeta del producto; lo genera vite.config.ts */
  const index: Record<string, string>;
  export default index;
}
