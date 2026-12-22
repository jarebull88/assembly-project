/**
 * Ilustraciones planas dentro de la escena 3D, en el mismo lenguaje que las flechas: dibujo de línea
 * (relleno blanco y contorno negro), como las viñetas del manual. Sirven para decir «ahora toca usar
 * esto» sin animar la herramienta: el martillo, el destornillador o las dos personas aparecen flotando
 * junto a la zona y la pieza hace el gesto sola.
 *
 * Las ilustraciones son imágenes (public/flat/, generadas con docs/ilustraciones-prompts.md y preparadas
 * con scripts/flat-images.py): contorno negro, blanco y un gris.
 *
 * Herramientas: miran siempre a la cámara. Personas: de pie sobre el suelo, giran solo sobre el eje vertical.
 */
import * as THREE from 'three';
import { FLAT_FILE, flatUrl, personFile, type FlatIcon, type PersonPose } from './flaticons';
export type { FlatIcon };

/** tamaño por defecto (metros): lado mayor de la ilustración; en las personas, el alto */
export const FLAT_SIZE: Record<FlatIcon, number> = {
  hammer: 0.22, 'screwdriver-cross': 0.22, 'screwdriver-flat': 0.22, allen: 0.14, 'allen-z': 0.16, level: 0.42, pencil: 0.18, tape: 0.34, wrench: 0.17, person: 1.75,
};
/** personas: distancia del punto donde se colocan (x = 0) a la punta de las manos, en metros (igual en todas las posturas) */
const HAND_X = 0.408;
/**
 * Alto de cada imagen de persona (metros) para una persona de 1,75 m (FLAT_SIZE.person). Se mide en la imagen la
 * distancia de la coronilla a los pies y se le da la altura de la cabeza en esa postura: de pie 1,75; andando 1,73;
 * empujando inclinada 1,62; en cuclillas levantando 1,31 (coincide con la medida de la espinilla). El alto de la
 * imagen incluye lo que sobresale por encima de la cabeza (las manos en «pared»). Al rehacer una imagen, volver a medir.
 */
const PERSON_HEIGHT: Record<PersonPose, number> = { lift: 1.329, carry: 1.755, tilt: 1.644, wall: 1.814 };

export interface FlatOpts { size?: number; flip?: boolean; tilt?: number; hand?: number; pose?: PersonPose }

/** postura por defecto según la altura de las manos (productos sin `pose`) */
const poseFor = (hand = 0.6): PersonPose => (hand > 1 ? 'wall' : hand > 0.7 ? 'tilt' : hand > 0.45 ? 'carry' : 'lift');

const loader = new THREE.TextureLoader();
const textures = new Map<string, THREE.Texture>();
function texture(file: string): THREE.Texture {
  let t = textures.get(file);
  if (!t) {
    t = loader.load(flatUrl(file));
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    textures.set(file, t);
  }
  return t;
}
const PLANE = new THREE.PlaneGeometry(1, 1);

/** imagen en un plano: las herramientas centradas; las personas con los pies en y = 0 y las manos en x = HAND_X */
function imagePlane(file: string, size: number, person: boolean): THREE.Mesh {
  const map = texture(file);
  const mat = new THREE.MeshBasicMaterial({
    map, side: THREE.DoubleSide, toneMapped: false,
    ...(person ? { alphaTest: 0.5 } : { transparent: true, depthTest: false, depthWrite: false }),
  });
  const mesh = new THREE.Mesh(PLANE, mat);
  mesh.renderOrder = person ? 0 : 60;
  mesh.visible = false;
  const fit = () => {
    const img = map.image as { width: number; height: number } | undefined;
    if (!img?.width) return;
    const k = img.width / img.height;
    if (person) { mesh.scale.set(size * k, size, 1); mesh.position.set(HAND_X - (size * k) / 2, size / 2, 0); }
    else { const w = k >= 1 ? size : size * k, h = k >= 1 ? size / k : size; mesh.scale.set(w, h, 1); }
    mesh.visible = true;
  };
  // la textura se carga en segundo plano: el plano se ajusta y se muestra cuando llega
  const wait = () => ((map.image as { width?: number } | undefined)?.width ? fit() : requestAnimationFrame(wait));
  wait();
  return mesh;
}

/**
 * Grupo exterior (posición en la escena) con uno interior que se orienta a la cámara cada fotograma
 * (`userData.billboard`: 'full' las herramientas, true —solo eje vertical— las personas).
 */
export function makeFlat(icon: FlatIcon, o: FlatOpts = {}): THREE.Group {
  const size = o.size ?? FLAT_SIZE[icon];
  const person = icon === 'person';
  const outer = new THREE.Group(), inner = new THREE.Group(), art = new THREE.Group();
  const pose = o.pose ?? poseFor(o.hand);
  const file = person ? personFile(pose) : FLAT_FILE[icon];
  art.add(imagePlane(file, person ? (PERSON_HEIGHT[pose] * size) / FLAT_SIZE.person : size, person));
  if (o.flip) art.scale.x = -1;
  if (o.tilt) art.rotation.z = (o.tilt * Math.PI) / 180;
  inner.add(art);
  inner.userData.billboard = person ? true : 'full';
  inner.userData.bob = person ? 0 : size * 0.08;
  outer.add(inner);
  return outer;
}
