/** navegador: carga los diccionarios de interfaz empaquetados por Vite */
import { initI18n, type Dict } from './index';

const files = import.meta.glob<Dict>('./*.json', { eager: true, import: 'default' });
initI18n(Object.fromEntries(Object.entries(files).map(([p, d]) => [p.slice(2, -5), d])));
