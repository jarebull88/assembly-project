import type * as THREE from 'three';
import type { Tone } from '../src/engine/style';

export interface BuildCtx {
  /** tono indicado en el nodo del producto (si lo hay) */
  tone?: Tone;
}

/**
 * Agujero que necesita una pieza al montarse: un tramo en coordenadas de la pieza
 * (desde `at`, en la dirección `dir`, a lo largo de `len`) con radio `r`. Donde ese
 * tramo atraviesa una tabla del producto montado, el motor dibuja el agujero.
 */
export interface HoleSpec {
  at: [number, number, number]; dir: [number, number, number]; len: number; r: number;
  /**
   * Ranura en bocallave (en vez de agujero redondo): la pieza entra por una boca
   * ancha (radio `entryR`) y se desliza `len` metros en la dirección `dir` hasta su
   * posición final. El agujero se dibuja desde la boca hasta la posición final.
   */
  slot?: { dir: [number, number, number]; len: number; entryR: number };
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
  /** agujeros que deja en las tablas donde se monta (ver HoleSpec) */
  holes?: (params: Record<string, any>) => HoleSpec[];
}

export const define = (e: LibEntry) => e;
