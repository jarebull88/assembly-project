/**
 * Estilo técnico tipo plano/manual: piezas blancas, contorno negro en espacio de
 * pantalla (inverted hull), aristas marcadas y un único color de acento que solo
 * se usa con intención (resaltar la zona de unión, la pieza que se mueve, un clic).
 */
import * as THREE from 'three';

export const THEME = {
  paper: '#f4f3ef',
  /** suelo un tono más oscuro que las piezas blancas, para que se recorten */
  floor: '#d9d6ce',
  grid: '#c3bfb5',
  ink: '#1a1a1a',
  /** color de intención: resaltados, clics */
  accent: '#ff5a1f',
  outlinePx: 1.7,
  edgeAngle: 28,
};

/** tonos permitidos para las piezas; el producto nunca define colores propios */
export const TONES = {
  body: '#ffffff',
  metal: '#dfe1e4',
  dark: '#9a9da2',
  cable: '#3a3a3d',
  /** herramientas que no vienen en la caja (destornillador…): gris medio, para que se vean ajenas al paquete */
  tool: '#8b8e94',
  /** plástico negro o gris oscuro (mangos, tapas) */
  black: '#454549',
  /** manta, alfombra o cartón de la caja: plana (2 mm), gris azulado, distinta del suelo y de las piezas */
  soft: '#c8d1db',
  lens: '#f7f5ee',
  beam: '#fff3c4',
} as const;
export type Tone = keyof typeof TONES;
export const isTone = (s: string): s is Tone => s in TONES;

export const ACCENT = new THREE.Color(THEME.accent);

export const outlineMaterial = new THREE.ShaderMaterial({
  uniforms: { w: { value: THEME.outlinePx }, res: { value: new THREE.Vector2(1, 1) } },
  side: THREE.BackSide,
  vertexShader: `uniform float w; uniform vec2 res;
    void main(){
      vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      vec3 n = normalMatrix * normal;
      vec2 d = (projectionMatrix * vec4(n, 0.0)).xy;
      float l = length(d); if (l > 1e-6) d /= l;
      p.xy += d * w * 2.0 / res * p.w;
      gl_Position = p;
    }`,
  fragmentShader: `void main(){ gl_FragColor = vec4(0.102, 0.102, 0.102, 1.0); }`,
});
export const edgeMaterial = new THREE.LineBasicMaterial({ color: THEME.ink });
export const inkMaterial = new THREE.MeshBasicMaterial({ color: THEME.ink });

/** cada malla tiene su propio material para poder resaltarla sin afectar a otras */
export function toneMaterial(tone: Tone): THREE.MeshLambertMaterial {
  const m = new THREE.MeshLambertMaterial({ color: TONES[tone] });
  if (tone === 'beam') {
    m.transparent = true; m.opacity = 0; m.depthWrite = false; m.side = THREE.DoubleSide;
  }
  // el relleno se aleja un poco para que las aristas negras no parpadeen (z-fighting) sobre las caras
  m.polygonOffset = true; m.polygonOffsetFactor = 1; m.polygonOffsetUnits = 1;
  if (tone === 'lens') m.emissive = new THREE.Color(0, 0, 0);
  // superficies de apoyo (manta): detrás de las piezas que descansan encima, como el suelo
  if (tone === 'soft') { m.polygonOffset = true; m.polygonOffsetFactor = 2; m.polygonOffsetUnits = 6; }
  m.userData.base = m.color.clone();
  m.userData.tone = tone;
  return m;
}

export interface MeshOpts {
  tone?: Tone;
  outline?: boolean;
  /** false o ángulo umbral en grados */
  edges?: boolean | number;
  shadow?: boolean;
  /** pequeño desplazamiento de profundidad para detalles pegados a una superficie */
  decal?: boolean;
}

/** malla con el look técnico (relleno + contorno + aristas) */
export function styledMesh(geo: THREE.BufferGeometry, o: MeshOpts = {}): THREE.Group {
  const tone = o.tone ?? 'body';
  const g = new THREE.Group();
  const mat = toneMaterial(tone);
  if (o.decal) { mat.polygonOffset = true; mat.polygonOffsetFactor = -2; mat.polygonOffsetUnits = -2; }
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = o.shadow ?? tone !== 'beam';
  m.receiveShadow = tone === 'soft';
  m.userData.styled = true;
  g.add(m);
  if (tone === 'beam') return g;
  if (o.outline ?? true) g.add(new THREE.Mesh(geo, outlineMaterial));
  if (o.edges !== false) {
    const ang = typeof o.edges === 'number' ? o.edges : THEME.edgeAngle;
    g.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, ang), edgeMaterial));
  }
  return g;
}
