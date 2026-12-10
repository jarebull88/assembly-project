/**
 * Formato de producto: fuente de verdad única.
 * Los tipos TypeScript se derivan de aquí (z.infer) y el mismo esquema
 * valida los JSON en `npm run validate` y al cargar en desarrollo.
 *
 * Convenciones: metros, grados, segundos. Y es arriba.
 * Referencia completa: docs/formato-producto.md
 */
import { z } from 'zod';
import { FLAT_ICONS, PERSON_POSES } from './flaticons';

const vec3 = z.tuple([z.number(), z.number(), z.number()]);
const span = z.tuple([z.number(), z.number()]).refine(([a, b]) => b >= a, 't: [inicio, fin] con fin >= inicio');
const id = z.string().regex(/^[a-z0-9][a-zA-Z0-9-]*$/, 'id en minúsculas, números y guiones');
const textKey = z.string().min(1);
const ease = z.enum(['inOut', 'linear', 'in', 'out', 'back']);

/* ---------- modelo: árbol de nodos ---------- */

export type ModelNode = {
  id: string;
  use: string;
  params?: Record<string, unknown>;
  material?: string;
  pos?: [number, number, number];
  rot?: [number, number, number];
  scale?: number;
  visible?: boolean;
  children?: ModelNode[];
};

export const modelNode: z.ZodType<ModelNode> = z.lazy(() =>
  z.object({
    id,
    /** "group", "gen:<generador>" o "lib:<pieza>" */
    use: z.string().regex(/^(group|gen:[a-z0-9-]+|lib:[a-z0-9-]+)$/),
    params: z.record(z.unknown()).optional(),
    /** tono técnico: body | metal | dark | cable | soft (ver style.ts) */
    material: z.string().optional(),
    pos: vec3.optional(),
    rot: vec3.optional(),
    scale: z.number().positive().optional(),
    visible: z.boolean().optional(),
    children: z.array(modelNode).optional(),
  }).strict(),
);

/* ---------- estados: poses reutilizables ---------- */

export const nodeOverride = z.object({
  visible: z.boolean().optional(),
  pos: vec3.optional(),
  rot: vec3.optional(),
  scale: z.number().positive().optional(),
}).strict();

/* ---------- acciones ---------- */

const base = { t: span };
const target = { part: id };

const transformAction = <N extends string>(name: N) => z.object({
  do: z.literal(name), ...base, ...target,
  from: vec3.optional(), to: vec3.optional(), by: vec3.optional(), ease: ease.optional(),
}).strict();

export const action = z.discriminatedUnion('do', [
  /** desplazamiento genérico; insert y slide son lo mismo con intención distinta */
  transformAction('move'),
  transformAction('insert'),
  transformAction('slide'),
  z.object({
    do: z.literal('rotate'), ...base, ...target, axis: z.enum(['x', 'y', 'z']),
    from: z.number().optional(), to: z.number().optional(), by: z.number().optional(), ease: ease.optional(),
  }).strict(),
  /** gira y avanza a lo largo del eje (tornillos, tuercas, bombillas) */
  z.object({
    do: z.literal('screw'), ...base, ...target, axis: z.enum(['x', 'y', 'z']),
    turns: z.number(), advance: z.number().default(0), ease: ease.optional(),
  }).strict(),
  /** pose completa (posición + rotación): tumbar, levantar, recolocar */
  z.object({
    do: z.literal('lay'), ...base, ...target,
    from: nodeOverride.pick({ pos: true, rot: true }).optional(),
    to: nodeOverride.pick({ pos: true, rot: true }), ease: ease.optional(),
  }).strict(),
  z.object({
    do: z.literal('flip'), ...base, ...target, axis: z.enum(['x', 'y', 'z']).default('x'), ease: ease.optional(),
  }).strict(),
  z.object({ do: z.literal('scale'), ...base, ...target, from: z.number().optional(), to: z.number(), ease: ease.optional() }).strict(),
  z.object({ do: z.literal('show'), ...base, ...target, scale: z.number().positive().default(1) }).strict(),
  z.object({ do: z.literal('hide'), ...base, ...target }).strict(),
  /** color con intención: marca la pieza o zona que importa en ese momento */
  z.object({
    do: z.literal('highlight'), ...base,
    part: z.union([id, z.array(id).min(1)]), pulse: z.boolean().default(false),
  }).strict(),
  /** "clic": etiqueta destacada + pulso de resaltado en la zona */
  z.object({
    do: z.literal('click'), ...base, in: id.optional(), at: vec3, part: id.optional(),
  }).strict(),
  z.object({ do: z.literal('glow'), ...base, ...target, from: z.number().default(0), to: z.number() }).strict(),
  z.object({
    do: z.literal('arrow'), ...base, in: id.optional(), at: vec3, rot: vec3.optional(),
    type: z.enum(['straight', 'arc']),
    length: z.number().positive().optional(),
    radius: z.number().positive().optional(), from: z.number().optional(), to: z.number().optional(),
    thickness: z.number().positive().optional(),
  }).strict(),
  /** ilustración plana (herramienta o persona) que aparece flotando: «ahora toca usar esto» */
  z.object({
    do: z.literal('tool'), ...base, in: id.optional(), at: vec3,
    icon: z.enum(FLAT_ICONS), size: z.number().positive().optional(),
    flip: z.boolean().default(false), tilt: z.number().default(0),
    /** personas: altura de las manos (fracción del alto) */
    hand: z.number().min(0.2).max(1.3).optional(),
    /** personas: postura (levantar en cuclillas, llevar, empujar para inclinar, sujetar en alto contra la pared) */
    pose: z.enum(PERSON_POSES).optional(),
  }).strict(),
  z.object({
    do: z.literal('label'), ...base, in: id.optional(), at: vec3,
    text: textKey, style: z.enum(['normal', 'accent']).default('normal'), dy: z.number().default(0),
  }).strict(),
  /** cable flexible: puntos (o fotogramas clave de puntos) en el marco de un nodo */
  z.object({
    do: z.literal('cable'), ...base, in: id.optional(), r: z.number().positive().default(0.0035),
    keys: z.array(z.object({ t: z.number(), pts: z.array(vec3).min(2) }).strict()).min(1),
    ease: ease.optional(),
  }).strict(),
]);

/* ---------- cámara y pasos ---------- */

export const camera = z.object({
  pos: vec3,
  target: vec3,
  /** giro automático en grados por segundo */
  autoRotate: z.number().optional(),
}).strict();

export const note = z.object({ type: z.enum(['info', 'warning']), text: textKey }).strict();

export const step = z.object({
  id,
  /** segundos que dura el bucle */
  duration: z.number().positive(),
  camera: z.union([z.string(), camera]),
  /** estados nombrados que se aplican en orden antes del estado propio */
  use: z.array(z.string()).default([]),
  state: z.record(id, nodeOverride).default({}),
  actions: z.array(action).default([]),
  /**
   * Piezas del paso. El nombre sale de parts.<id> (textos del producto) o, para
   * herrajes de la biblioteca, de lib.<pieza> (textos comunes, src/i18n).
   */
  parts: z.array(z.object({ part: id, qty: z.number().int().positive() }).strict()).default([]),
  /**
   * Vistas de detalle como las del manual: un círculo ampliado de la zona `at`
   * (en el marco del nodo `in`), de `radius` metros, unido con una línea al punto.
   * `t`: cuándo se muestra (por defecto, todo el paso).
   */
  /** vistas de detalle: hasta dos a la vez (la segunda, a la derecha). `mark: "no"` = lo que NO hay que hacer (aspa);
   *  `only`: dibujar solo esos nodos (ejemplos fuera de escena, sin línea guía); `view`: dirección de la mirada */
  zoom: z.array(z.object({
    at: vec3, in: id.optional(), radius: z.number().positive(), t: span.optional(),
    mark: z.enum(['no']).optional(), only: z.array(id).optional(), view: vec3.optional(),
  }).strict()).default([]),
  /** paso de comprobar el contenido de la caja: muestra la tira de miniaturas */
  inventory: z.boolean().default(false),
  notes: z.array(note).default([]),
  /** instante que se muestra en pausa o con movimiento reducido (por defecto 0,75 × duración) */
  poster: z.number().optional(),
}).strict();

/** enlace a una ficha de la web de IKEA de un país: https://www.ikea.com/<país>/<idioma>/p/<nombre>-<referencia>/ */
const storeUrl = z.string().regex(/^https:\/\/www\.ikea\.com\/[a-z]{2}\/[a-z]{2}\/p\/[^?#]*\d{8}\/?$/, 'enlace de ficha de IKEA: https://www.ikea.com/<país>/<idioma>/p/…-<referencia>/');

export const product = z.object({
  id,
  brand: z.string(),
  /** nombre comercial tal y como figura en la ficha (no se traduce) */
  name: z.string().min(1),
  /** referencia del artículo, solo dígitos (20611127); la UI la formatea */
  reference: z.string().regex(/^\d{8}$/, 'referencia de 8 dígitos sin puntos'),
  category: z.string(),
  /**
   * Imágenes publicables, rutas relativas a products/<id>/media/.
   * photo: foto del producto sobre fondo blanco (portada, buscador, ficha).
   * dimensions: plano técnico con medidas (opcional, ficha).
   */
  media: z.object({
    photo: z.string().optional(),
    dimensions: z.string().optional(),
  }).strict().default({}),
  officialUrl: z.string().url().optional(),
  /**
   * Fichas de la misma referencia en las webs de IKEA de otros países. La referencia y el nombre cambian
   * de un país a otro (RAGGBERG: 20611127 en España, 50611159 en México), así que no se pueden deducir:
   * se pega el enlace tal cual y de él salen el país y el idioma. Sin enlace de un país, el botón de la
   * ficha busca el nombre del producto en la web de ese país.
   */
  storeUrls: z.array(storeUrl).default([]),
  /**
   * Otras referencias de la misma guía (mismo manual, solo cambia el acabado o el color).
   * La principal es `reference`; aquí van las demás. Cada una tiene su propia dirección
   * (con canonical a la principal), foto y enlace a la tienda. El 3D no cambia: sigue blanco.
   * Los nombres de cada acabado van en los textos por idioma (`variants.<referencia>`).
   */
  /**
   * Artículos relacionados: referencias de otros productos que van con este (la base de una estantería,
   * insertos, puertas…). Siempre explícitos, nunca por el nombre de la serie: no todo KALLAX encaja con todo KALLAX.
   * Basta declararlo en uno de los dos: la relación se muestra en ambos. Puede apuntar a una referencia que
   * aún no tiene guía (aparece sola cuando se publique) o a una variante (enlaza a ese acabado).
   */
  related: z.array(z.string().regex(/^\d{8}$/, 'referencia de 8 dígitos sin puntos')).default([]),
  variants: z.array(z.object({
    reference: z.string().regex(/^\d{8}$/, 'referencia de 8 dígitos sin puntos'),
    /** foto de esta referencia (media/), sobre fondo blanco */
    photo: z.string().optional(),
    officialUrl: z.string().url().optional(),
    storeUrls: z.array(storeUrl).default([]),
  }).strict()).default([]),
  manual: z.string().optional(),
  dimensions: z.record(z.number()).default({}),
  /**
   * Datos de montaje que no se deducen del modelo (para la dificultad y la ficha).
   * El nivel se calcula en src/app/difficulty.ts; `difficulty` lo fuerza (1–5).
   */
  assembly: z.object({
    /** personas necesarias (el manual lo indica con el dibujo de dos personas) */
    people: z.number().int().min(1).max(4).default(1),
    /** hay que fijarlo a la pared */
    wallFix: z.boolean().default(false),
    /** módulos que se montan aparte (cajones, puertas, estantes con herrajes) */
    modules: z.number().int().min(0).default(0),
    /** herramientas que no vienen en la caja ni salen en el modelo (claves de texto: tools.level…) */
    tools: z.array(z.string()).default([]),
    difficulty: z.number().int().min(1).max(5).optional(),
  }).strict().default({}),
  model: z.array(modelNode).min(1),
  cameras: z.record(camera).default({}),
  states: z.record(z.object({
    nodes: z.record(id, nodeOverride).default({}),
    actions: z.array(action).default([]),
  }).strict()).default({}),
  steps: z.array(step).min(1),
  /**
   * Tutoriales del mismo producto (p. ej. KALLAX de pie o en horizontal). Cada uno es
   * una lista ordenada de ids de `steps` (los comunes se repiten en los dos). Sin
   * `tutorials`, hay un solo tutorial con todos los pasos. El primero es el principal:
   * sus pasos se enlazan como #paso-3 y los de los demás como #<id>-paso-3. El nombre
   * de cada uno sale de los textos (tutorials.<id>). No confundir con `variants`
   * (otras referencias de color con la misma guía).
   */
  tutorials: z.array(z.object({ id, steps: z.array(id).min(1) }).strict()).default([]),
}).strict().refine(p => p.id === `${p.brand.toLowerCase()}-${p.reference}`, {
  message: 'el id debe ser <marca>-<referencia> (p. ej. ikea-20611127) y coincidir con la carpeta',
  path: ['id'],
}).refine(p => new Set([p.reference, ...p.variants.map(v => v.reference)]).size === p.variants.length + 1, {
  message: 'las referencias de las variantes deben ser distintas entre sí y de la principal',
  path: ['variants'],
});

/** textos de un producto en un idioma */
export const productText = z.object({
  subtitle: z.string(),
  /** slug de la URL en este idioma, sin la referencia (opcional; por defecto marca + nombre + tipo y material) */
  slug: z.string().optional(),
  parts: z.record(z.string()).default({}),
  labels: z.record(z.string()).default({}),
  notes: z.record(z.string()).default({}),
  tools: z.record(z.string()).default({}),
  steps: z.record(z.object({ title: z.string(), detail: z.string().default('') }).strict()),
  /**
   * Acabados por referencia (solo si el producto tiene `variants`): `label` es el nombre corto
   * («efecto roble tinte blanco»); `subtitle` el de la ficha de la tienda de esa referencia
   * (la principal usa el `subtitle` de arriba).
   */
  variants: z.record(z.object({ label: z.string(), subtitle: z.string().optional() }).strict()).default({}),
  /** nombre de cada tutorial cuando hay varios (tutorials.<id>), p. ej. «De pie» */
  tutorials: z.record(z.string()).default({}),
}).strict();

export type Product = z.infer<typeof product>;
export type Step = z.infer<typeof step>;
export type Action = z.infer<typeof action>;
export type Camera = z.infer<typeof camera>;
export type NodeOverride = z.infer<typeof nodeOverride>;
export type ProductText = z.infer<typeof productText>;
export type Ease = z.infer<typeof ease>;
export type Vec3 = [number, number, number];
