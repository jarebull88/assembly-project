import type * as THREE from 'three';
import type { Tone } from '../src/engine/style';

export interface BuildCtx {
  /** tono indicado en el nodo del producto (si lo hay) */
  tone?: Tone;
}

export interface LibEntry {
  /** "gen:<nombre>" para generadores con medidas, "lib:<nombre>" para piezas modeladas */
  id: string;
  /** descripción breve para quien escribe productos */
  description: string;
  category: 'generator' | 'hardware' | 'tool' | 'electrical' | 'special';
  /**
   * Código impreso en los manuales IKEA (p. ej. "100001"). Es la clave para
   * reconocer herrajes al leer un manual. null mientras no se haya verificado.
   */
  ikeaCode?: string | null;
  /** parámetros por defecto (en metros) */
  defaults?: Record<string, number | string | boolean>;
  build: (params: Record<string, any>, ctx: BuildCtx) => THREE.Object3D;
}

export const define = (e: LibEntry) => e;
