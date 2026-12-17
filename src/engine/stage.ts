/**
 * Escenario 3D: renderiza un producto, reproduce sus pasos en bucle y gestiona
 * cámara y gestos (arrastrar para girar, pellizcar/rueda para zoom, doble toque
 * para centrar). No conoce la interfaz: la app escucha `onFrame`.
 */
import * as THREE from 'three';
import { addHoles, buildModel, type BuiltNode } from './build';
import { makeFlat } from './flat';
import type { Action, Camera, Product, Vec3 } from './schema';
import { ACCENT, THEME, outlineMaterial, toneMaterial } from './style';
import { DEG, clamp, evaluate, posterTime, restPose, stepActions, type Frame, type NodeState } from './timeline';

export interface FrameInfo { step: number; t: number; duration: number; playing: boolean; /** piezas resaltadas en naranja ahora (id → intensidad 0–1) */ highlight: ReadonlyMap<string, number> }
type ArrowAction = Extract<Action, { do: 'arrow' }>;
type ToolAction = Extract<Action, { do: 'tool' }>;

/** pausa al final de cada paso en modo secuencia (s) */
const SEQ_HOLD = 0.6;
/** segundos (reales) que el paso se queda quieto en su posición final antes de reiniciar el bucle */
export const LOOP_HOLD = 2;
const reducedMotion = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

export class Stage {
  onFrame?: (i: FrameInfo) => void;
  /** modo secuencia (reproducir todo): se llama al terminar cada paso en lugar de repetirlo */
  onStepEnd?: () => void;
  sequence = false;
  /** traducción de claves de etiquetas */
  translate: (key: string) => string = k => k;

  private renderer: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private cam = new THREE.PerspectiveCamera(32, 1, 0.01, 40);
  private world = new THREE.Group();
  private product?: Product;
  private nodes = new Map<string, BuiltNode>();
  private rest = new Map<string, NodeState>();
  private arrows = new Map<string, THREE.Group>();
  private flats = new Map<string, THREE.Group>();
  private cables = new Map<string, { mesh: THREE.Mesh; sig: string }>();
  private labelEls = new Map<string, HTMLDivElement>();
  private allMeshes: THREE.Mesh[] = [];

  private cur = 0;
  private t = 0;
  private playing = true;
  private speed = 1;
  private camPos = new THREE.Vector3();
  private camTgt = new THREE.Vector3();
  private orb = { az: 0, el: 0, zoom: 1 };
  private insets = { top: 0, bottom: 0, extra: 0, right: 0 };
  private raf = 0;
  private clock = new THREE.Clock();
  private ro: ResizeObserver;
  private snapCamera = true;
  private lastFrame?: Frame;

  /** opts.wheel: false para no capturar la rueda (modelo dentro de una página); opts.zoom: alejar o acercar el encuadre base */
  constructor(private canvas: HTMLCanvasElement, private host: HTMLElement, private labelsEl: HTMLElement, private opts: { wheel?: boolean; zoom?: number; /** reloj externo: no hay bucle propio, se avanza con `manualFrame` (exportar vídeo) */ manual?: boolean } = {}) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
    this.renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.setupScene();
    this.setupGestures();
    this.ro = new ResizeObserver(() => this.resize());
    this.ro.observe(host);
    this.resize();
    this.playing = !reducedMotion();
  }

  /* ---------- escena base: papel, rejilla técnica, luces ---------- */
  private setupScene() {
    const paper = new THREE.Color(THEME.paper);
    this.scene.background = paper;
    this.scene.fog = new THREE.Fog(paper, 4.5, 11);
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0xd8d4cc, 2.2));
    const sun = new THREE.DirectionalLight(0xffffff, 1.5);
    sun.position.set(1.4, 3.2, 2.2);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    Object.assign(sun.shadow.camera, { left: -1.6, right: 1.6, top: 1.6, bottom: -1.6, near: 0.5, far: 8 });
    sun.shadow.bias = -0.0004;
    sun.shadow.radius = 4;
    this.scene.add(sun);
    const fill = new THREE.DirectionalLight(0xffffff, 0.9);
    fill.position.set(-2.5, 1.2, 1.5);
    this.scene.add(fill);
    // el suelo se dibuja «un poco detrás»: así el contorno y las aristas de las piezas
    // apoyadas en él (que están a su misma altura) siempre quedan por delante
    const floorMat = new THREE.MeshLambertMaterial({ color: THEME.floor, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 6 });
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), floorMat);
    floor.rotation.x = -Math.PI / 2;
    floor.receiveShadow = true;
    this.scene.add(floor);
    // rejilla técnica de 10 cm, limitada para evitar moiré en el horizonte
    const grid = new THREE.GridHelper(6, 60, THEME.grid, THEME.grid);
    grid.position.y = 0.0004;
    (grid.material as THREE.Material).transparent = true;
    (grid.material as THREE.Material).opacity = 0.5;
    this.scene.add(grid);
    this.scene.add(this.world);
  }

  /* ---------- carga de producto ---------- */
  load(product: Product, startStep = 0) {
    this.world.clear();
    this.arrows.clear(); this.flats.clear(); this.cables.clear();
    this.labelsEl.innerHTML = ''; this.labelEls.clear();
    this.product = product;
    this.nodes = buildModel(product.model, this.world);
    this.rest = restPose(product.model);
    addHoles(product.model, this.nodes, this.rest);
    this.allMeshes = [...new Set([...this.nodes.values()].flatMap(n => n.meshes))];
    // flechas: se crean una vez por acción y se cuelgan del nodo indicado
    product.steps.forEach(step => {
      for (const { a, key } of stepActions(product, step)) {
        if (a.do === 'tool') {
          const f = makeFlatTool(a);
          f.visible = false;
          this.parentOf(a.in).add(f);
          this.flats.set(key, f);
          continue;
        }
        if (a.do !== 'arrow') continue;
        const g = makeArrow(a);
        g.visible = false;
        this.parentOf(a.in).add(g);
        this.arrows.set(key, g);
      }
    });
    this.setStep(startStep);
    if (!this.raf && !this.opts.manual) this.loop();
  }

  private parentOf(id?: string): THREE.Object3D {
    if (!id) return this.world;
    const n = this.nodes.get(id);
    if (!n) throw new Error(`Pieza desconocida: ${id}`);
    return n.obj;
  }

  /* ---------- control ---------- */
  get step() { return this.cur; }
  get isPlaying() { return this.playing; }
  setStep(i: number) {
    if (!this.product) return;
    this.cur = clamp(i, 0, this.product.steps.length - 1);
    this.t = this.playing ? 0 : posterTime(this.product.steps[this.cur]);
    this.orb = { az: 0, el: 0, zoom: 1 };
    if (reducedMotion()) this.snapCamera = true;
  }
  play() { if (!this.playing) { this.playing = true; if (this.product && this.t >= posterTime(this.product.steps[this.cur]) - 0.01) this.t = 0; } }
  pause() { this.playing = false; }
  toggle() { this.playing ? this.pause() : this.play(); return this.playing; }
  replay() { this.t = 0; this.playing = true; }
  /** salta a un instante y pausa (revisión visual de pasos) */
  seek(t: number) { this.t = t; this.playing = false; this.snapCamera = true; }
  setSpeed(s: number) { this.speed = s; }
  recenter() { this.orb = { az: 0, el: 0, zoom: 1 }; }
  /** márgenes de la interfaz (px) para encuadrar el modelo en el hueco libre */
  /**
   * Márgenes de la interfaz sobre el lienzo (px). `extra`: banda adicional abajo (p. ej. la tira de piezas)
   * que, además de desplazar el centro, abre el campo de visión para que el encuadre del paso quepa entero encima.
   */
  /** `right`: banda a la derecha (p. ej. el panel del vídeo): el modelo se centra en el hueco libre de la izquierda */
  setInsets(top: number, bottom: number, extra = 0, right = 0) { this.insets = { top, bottom, extra, right }; this.resize(); }

  /** detiene el bucle de render (fuera de pantalla o con otro visor abierto) */
  suspend() { cancelAnimationFrame(this.raf); this.raf = 0; }
  resume() { if (!this.raf && this.product) { this.clock.getDelta(); this.loop(); } }

  dispose() {
    cancelAnimationFrame(this.raf); this.raf = 0;
    this.ro.disconnect();
    this.zoomSlots.forEach(z => z.rt.dispose());
    this.renderer.dispose();
  }

  /* ---------- gestos ---------- */
  private setupGestures() {
    const el = this.canvas;
    const ptrs = new Map<number, [number, number]>();
    let pinch0 = 0, lastTap = 0;
    el.addEventListener('pointerdown', e => {
      el.setPointerCapture(e.pointerId);
      ptrs.set(e.pointerId, [e.clientX, e.clientY]);
      const now = performance.now();
      if (e.pointerType === 'touch' && now - lastTap < 300) this.recenter();
      lastTap = now;
    });
    el.addEventListener('pointermove', e => {
      const p = ptrs.get(e.pointerId);
      if (!p) return;
      if (ptrs.size === 1) {
        this.orb.az -= (e.clientX - p[0]) * 0.008;
        this.orb.el = clamp(this.orb.el + (e.clientY - p[1]) * 0.006, -0.9, 0.9);
      }
      ptrs.set(e.pointerId, [e.clientX, e.clientY]);
      if (ptrs.size === 2) {
        const [a, b] = [...ptrs.values()];
        const d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        if (pinch0) this.orb.zoom = clamp(this.orb.zoom * pinch0 / d, 0.35, 2.5);
        pinch0 = d;
      }
    });
    const up = (e: PointerEvent) => { ptrs.delete(e.pointerId); pinch0 = 0; };
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);
    if (this.opts.wheel !== false) el.addEventListener('wheel', e => { e.preventDefault(); this.orb.zoom = clamp(this.orb.zoom * Math.exp(e.deltaY * 0.001), 0.35, 2.5); }, { passive: false });
    el.addEventListener('dblclick', () => this.recenter());
  }

  private resize() {
    const w = this.host.clientWidth, h = this.host.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    const { top, extra } = this.insets, bottom = this.insets.bottom + extra;
    const free = Math.max(1, h - top - bottom);
    this.cam.aspect = w / h;
    // en vertical se abre el campo de visión para que quepa la pieza
    const fov0 = w / free < 1 ? 44 : 32;
    // con una banda a la derecha (panel del vídeo) el modelo debe caber en el ancho que queda
    const k = (extra > 0 ? h / Math.max(1, h - extra) : 1) * (this.insets.right > 0 ? w / Math.max(1, w - this.insets.right) : 1);
    this.cam.fov = (2 * Math.atan(Math.tan((fov0 * Math.PI) / 360) * k) * 180) / Math.PI;
    // desplaza el centro óptico al hueco libre entre barras
    this.cam.setViewOffset(w, h, this.insets.right / 2, (bottom - top) / 2, w, h);
    this.cam.updateProjectionMatrix();
    outlineMaterial.uniforms.res.value.set(w, h);
  }

  private cameraFor(i: number): Camera {
    const c = this.product!.steps[i].camera;
    if (typeof c !== 'string') return c;
    const named = this.product!.cameras[c];
    if (!named) throw new Error(`Cámara desconocida: ${c}`);
    return named;
  }

  /* ---------- bucle ---------- */
  private loop = () => {
    this.raf = requestAnimationFrame(this.loop);
    this.frame(Math.min(this.clock.getDelta(), 0.05), true);
  };

  /**
   * Un fotograma con tiempo externo (exportar vídeo): pone el paso y el instante exactos y pinta con un `dt` fijo,
   * así el resultado no depende de la velocidad del ordenador. `snap`: la cámara salta al encuadre sin viajar. `orbit`: giro horizontal añadido (rad).
   */
  manualFrame(step: number, t: number, dt: number, snap = false, orbit = 0) {
    if (!this.product) return;
    if (step !== this.cur) this.setStep(step);
    this.orb.az = orbit; // giro horizontal (rad): el vídeo gira el modelo despacio en el cierre
    this.playing = false;
    this.t = t;
    if (snap) this.snapCamera = true;
    this.frame(dt, false);
  }

  private frame(dt: number, advance: boolean) {
    if (!this.product) return;
    if (advance && this.playing) {
      const d = this.product.steps[this.cur].duration;
      this.t += dt * this.speed;
      if (!this.sequence) this.t %= d + LOOP_HOLD * this.speed;
      else if (this.t >= d + SEQ_HOLD) { this.t = d + SEQ_HOLD; this.onStepEnd?.(); }
    }
    // tras onStepEnd el paso puede haber cambiado: se lee de nuevo
    const step = this.product.steps[this.cur];
    const tt = Math.min(this.t, step.duration);
    const frame = evaluate(this.product, step, tt, this.rest);
    this.apply(frame);
    this.updateCamera(dt);
    this.scene.updateMatrixWorld();
    this.updateLabels(frame);
    // el grosor del contorno es por lienzo: puede haber varios escenarios en la página
    outlineMaterial.uniforms.res.value.set(this.host.clientWidth, this.host.clientHeight);
    this.renderer.render(this.scene, this.cam);
    this.renderZoom(step, tt);
    this.onFrame?.({ step: this.cur, t: tt, duration: step.duration, playing: this.playing, highlight: frame.highlight });
  }

  /* ---------- vistas de detalle (círculo ampliado, como en el manual) ---------- */
  // hasta dos a la vez: lo que hay que hacer y, al lado, lo que no (con aspa)
  private zoomSlots: { rt: THREE.WebGLRenderTarget; disc: THREE.Mesh; ring: THREE.Mesh; line: THREE.Mesh; cross: THREE.Group; ringMat: THREE.MeshBasicMaterial; badgeMat: THREE.MeshBasicMaterial; tick: THREE.Group; x: THREE.Group }[] = [];
  private zoomCam = new THREE.PerspectiveCamera(30, 1, 0.001, 40);
  private hud?: { scene: THREE.Scene; cam: THREE.OrthographicCamera };

  private zoomSlot(k: number) {
    if (!this.hud) this.hud = { scene: new THREE.Scene(), cam: new THREE.OrthographicCamera(0, 1, 1, 0, -1, 1) };
    while (this.zoomSlots.length <= k) {
      const rt = new THREE.WebGLRenderTarget(512, 512, { samples: 4 });
      const ink = new THREE.MeshBasicMaterial({ color: THEME.ink });
      const disc = new THREE.Mesh(new THREE.CircleGeometry(1, 64), new THREE.MeshBasicMaterial({ map: rt.texture }));
      const ringMat = new THREE.MeshBasicMaterial({ color: THEME.ink });
      const ring = new THREE.Mesh(new THREE.RingGeometry(1, 1.06, 64), ringMat);
      // línea guía como tira de 2 px (las líneas WebGL solo tienen 1 px)
      const line = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0.5, 0, 0), ink);
      // marca en el borde (arriba a la derecha): insignia redonda con ✓ (sí) o ✗ (no), en blanco sobre el color del borde
      const white = new THREE.MeshBasicMaterial({ color: '#ffffff' });
      const badgeMat = new THREE.MeshBasicMaterial({ color: THEME.ink });
      const cross = new THREE.Group();
      const dot = new THREE.Mesh(new THREE.CircleGeometry(1, 32), badgeMat); dot.renderOrder = 2;
      const bar = (cx: number, cy: number, w: number, a: number) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, 0.2), white); m.position.set(cx, cy, 0.01); m.rotation.z = a; m.renderOrder = 3; return m; };
      const x = new THREE.Group(); x.add(bar(0, 0, 1.05, Math.PI / 4), bar(0, 0, 1.05, -Math.PI / 4));
      const tick = new THREE.Group(); tick.add(bar(-0.27, -0.12, 0.5, -Math.PI / 4), bar(0.18, 0.04, 0.95, Math.PI / 4));
      cross.add(dot, x, tick);
      ring.renderOrder = 1;
      this.hud.scene.add(line, disc, ring, cross);
      this.zoomSlots.push({ rt, disc, ring, line, cross, ringMat, badgeMat, tick, x });
    }
    return this.zoomSlots[k];
  }

  /** solo esos nodos (y las luces) visibles mientras se pinta un ejemplo aislado; devuelve cómo deshacerlo */
  private isolate(ids: string[]) {
    const keep = new Set<THREE.Object3D>(), up = new Set<THREE.Object3D>(), hidden: THREE.Object3D[] = [];
    for (const id of ids) {
      const o = this.nodes.get(id)?.obj; if (!o) continue;
      o.traverse(c => keep.add(c));
      for (let p = o.parent; p; p = p.parent) up.add(p);
    }
    const walk = (o: THREE.Object3D) => {
      for (const c of o.children) {
        if (keep.has(c) || (c as THREE.Light).isLight) continue;
        if (up.has(c)) { walk(c); continue; }
        if (c.visible) { c.visible = false; hidden.push(c); }
      }
    };
    walk(this.scene);
    return () => hidden.forEach(o => (o.visible = true));
  }

  private renderZoom(step: Product['steps'][number], t: number) {
    const active = step.zoom.filter(zz => !zz.t || (t >= zz.t[0] && t <= zz.t[1])).slice(0, 2);
    for (const s of this.zoomSlots) { s.disc.visible = s.ring.visible = s.line.visible = s.cross.visible = false; }
    if (!active.length) return;
    const w = this.host.clientWidth, h = this.host.clientHeight;
    const R = Math.max(56, Math.min(130, Math.min(w, h) * 0.17));
    active.forEach((z, k) => {
      const slot = this.zoomSlot(k);
      // punto de interés en el mundo y cámara de detalle en la misma dirección de mirada (o en la indicada)
      const target = new THREE.Vector3(...z.at);
      if (z.in) this.nodes.get(z.in)!.obj.localToWorld(target);
      const fwd = z.view ? new THREE.Vector3(...z.view).normalize() : target.clone().sub(this.cam.position).normalize();
      const dist = z.radius / Math.tan((this.zoomCam.fov * DEG) / 2);
      this.zoomCam.position.copy(target).addScaledVector(fwd, -dist);
      this.zoomCam.near = dist / 50; this.zoomCam.far = dist * 20;
      this.zoomCam.up.set(0, 1, 0);
      if (!z.view) this.zoomCam.up.copy(this.cam.up);
      this.zoomCam.lookAt(target);
      this.zoomCam.updateProjectionMatrix();
      const restore = z.only ? this.isolate(z.only) : null;
      outlineMaterial.uniforms.res.value.set(512, 512);
      this.renderer.setRenderTarget(slot.rt);
      this.renderer.render(this.scene, this.zoomCam);
      this.renderer.setRenderTarget(null);
      outlineMaterial.uniforms.res.value.set(w, h);
      restore?.();
      // círculos arriba a la izquierda del hueco libre (el segundo a la derecha del primero), con línea guía hasta el punto
      const cx = 16 + R + k * (2 * R + 14), cy = h - this.insets.top - 12 - R;
      slot.disc.position.set(cx, cy, 0); slot.disc.scale.setScalar(R);
      slot.ring.position.set(cx, cy, 0.4); slot.ring.scale.setScalar(R);
      // si hay un «no» a la vista, todos los círculos de ese momento se marcan: el del «no» en rojo con ✗ y los demás en verde con ✓
      const pair = active.some(a => a.mark === 'no'), bad = z.mark === 'no';
      const col = pair ? (bad ? SINO_NO : SINO_OK) : THEME.ink;
      slot.ringMat.color.set(col); slot.badgeMat.color.set(col);
      const B = Math.max(11, R * 0.22), off = R * 0.7071;
      slot.cross.position.set(cx + off, cy + off, 0.5); slot.cross.scale.setScalar(B);
      slot.x.visible = bad; slot.tick.visible = !bad;
      slot.disc.visible = slot.ring.visible = true;
      slot.cross.visible = pair;
      if (z.only) return;                          // ejemplo fuera de escena: sin línea guía
      const p = target.clone().project(this.cam);
      const px = ((p.x + 1) / 2) * w, py = ((p.y + 1) / 2) * h;
      const dir = new THREE.Vector2(px - cx, py - cy);
      const start = dir.lengthSq() > R * R ? dir.clone().setLength(R) : new THREE.Vector2();
      const len = dir.length() - start.length();
      slot.line.position.set(cx + start.x, cy + start.y, 0);
      slot.line.rotation.z = Math.atan2(dir.y, dir.x);
      slot.line.scale.set(Math.max(len, 0.001), 2, 1);
      slot.line.visible = dir.length() > R + 6;
    });
    const { scene, cam } = this.hud!;
    cam.right = w; cam.top = h; cam.updateProjectionMatrix();
    this.renderer.autoClear = false;
    this.renderer.clearDepth();
    this.renderer.render(scene, cam);
    this.renderer.autoClear = true;
  }

  private apply(f: Frame) {
    this.lastFrame = f;
    f.nodes.forEach((s, id) => {
      const o = this.nodes.get(id)!.obj;
      o.visible = s.visible;
      o.position.set(...s.pos);
      o.rotation.set(...s.rot);
      o.scale.setScalar(s.scale);
    });
    // color con intención: todo blanco salvo lo resaltado
    for (const m of this.allMeshes) {
      const mat = m.material as THREE.MeshLambertMaterial;
      if (mat.userData.tone === 'beam') mat.opacity = 0;
      else if (mat.userData.tone === 'lens') mat.emissive.setRGB(0, 0, 0);
      else mat.color.copy(mat.userData.base);
    }
    f.highlight.forEach((k, id) => {
      for (const m of this.nodes.get(id)?.meshes ?? []) {
        const mat = m.material as THREE.MeshLambertMaterial;
        if (mat.userData.tone === 'beam' || mat.userData.tone === 'lens') continue;
        mat.color.copy(mat.userData.base).lerp(ACCENT, k);
      }
    });
    f.glow.forEach((g, id) => {
      for (const m of this.nodes.get(id)?.meshes ?? []) {
        const mat = m.material as THREE.MeshLambertMaterial;
        if (mat.userData.tone === 'lens') mat.emissive.setRGB(0.9, 0.85, 0.6).multiplyScalar(Math.min(1, g));
        if (mat.userData.tone === 'beam') mat.opacity = 0.16 * g;
      }
    });
    // flechas
    this.arrows.forEach(a => (a.visible = false));
    for (const a of f.arrows) {
      const g = this.arrows.get(a.key);
      if (g) { g.visible = true; g.scale.setScalar(a.scale); this.faceCamera(g); }
    }
    // ilustraciones planas (herramientas y personas)
    this.flats.forEach(g => (g.visible = false));
    for (const a of f.tools) {
      const g = this.flats.get(a.key);
      if (!g) continue;
      const inner = g.children[0] as THREE.Group;
      g.visible = true; g.scale.setScalar(a.scale);
      inner.position.y = (inner.userData.bob ?? 0) * a.bob;
      this.faceCamera(g);
    }
    // cables: se regeneran solo si cambian los puntos
    const live = new Set<string>();
    for (const c of f.cables) {
      live.add(c.key);
      let e = this.cables.get(c.key);
      if (!e) {
        const mesh = new THREE.Mesh(new THREE.BufferGeometry(), toneMaterial('cable'));
        mesh.castShadow = true;
        this.parentOf(c.in).add(mesh);
        e = { mesh, sig: '' };
        this.cables.set(c.key, e);
      }
      const sig = c.pts.map(p => p.map(v => v.toFixed(4)).join(',')).join(';');
      if (sig !== e.sig) {
        e.mesh.geometry.dispose();
        e.mesh.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(c.pts.map(p => new THREE.Vector3(...p))), 48, c.r, 6, false);
        e.sig = sig;
      }
      e.mesh.visible = true;
    }
    this.cables.forEach((e, k) => { if (!live.has(k)) e.mesh.visible = false; });
  }

  private updateCamera(dt: number) {
    const c = this.cameraFor(this.cur);
    const gp = new THREE.Vector3(...c.pos), gt = new THREE.Vector3(...c.target);
    if (this.snapCamera) { this.camPos.copy(gp); this.camTgt.copy(gt); this.snapCamera = false; }
    const k = 1 - Math.exp(-dt * 3.2);
    this.camPos.lerp(gp, k); this.camTgt.lerp(gt, k);
    const off = this.camPos.clone().sub(this.camTgt);
    const sph = new THREE.Spherical().setFromVector3(off);
    const auto = c.autoRotate && !reducedMotion() ? c.autoRotate * DEG * this.t : 0;
    sph.theta += this.orb.az + auto;
    sph.phi = clamp(sph.phi - this.orb.el, 0.12, 2.6);
    // pantallas estrechas (móvil en vertical): la cámara se aleja para que quepa el ancho
    const aspect = this.cam.aspect;
    const pull = aspect < 0.8 ? Math.min(1.45, 1 + (0.8 - aspect) * 1.2) : 1;
    sph.radius *= this.orb.zoom * pull * (this.opts.zoom ?? 1);
    this.cam.position.copy(this.camTgt).add(off.setFromSpherical(sph));
    if (this.cam.position.y < 0.03) this.cam.position.y = 0.03;
    this.cam.lookAt(this.camTgt);
  }

  private updateLabels(f: Frame) {
    const w = this.host.clientWidth, h = this.host.clientHeight;
    const live = new Set<string>();
    const v = new THREE.Vector3();
    for (const l of f.labels) {
      live.add(l.key);
      let el = this.labelEls.get(l.key);
      if (!el) {
        el = document.createElement('div');
        el.className = `lab${l.style === 'accent' ? ' accent' : ''}`;
        el.textContent = this.translate(l.text);
        this.labelsEl.appendChild(el);
        this.labelEls.set(l.key, el);
      }
      v.set(...(l.at as Vec3));
      if (l.in) this.nodes.get(l.in)!.obj.localToWorld(v);
      v.project(this.cam);
      el.style.transform = `translate(${((v.x + 1) / 2) * w}px, ${((1 - v.y) / 2) * h - 10 - l.dy}px) translate(-50%, -100%)`;
      el.style.opacity = v.z < 1 ? '1' : '0';
    }
    this.labelEls.forEach((el, k) => { if (!live.has(k)) { el.remove(); this.labelEls.delete(k); } });
  }

  /** las flechas rectas giran sobre su propio eje para que la ilustración plana mire a la cámara */
  private faceCamera(outer: THREE.Group) {
    const inner = outer.children[0] as THREE.Group | undefined;
    if (!inner?.userData.billboard) return;
    outer.updateWorldMatrix(true, false);
    if (inner.userData.billboard === 'full') {
      // de frente a la cámara: deshace el giro del padre y copia el de la cámara
      const q = new THREE.Quaternion();
      outer.getWorldQuaternion(q);
      inner.quaternion.copy(q.invert().multiply(this.cam.quaternion));
      return;
    }
    const local = outer.worldToLocal(this.cam.position.clone());
    if (Math.hypot(local.x, local.z) > 1e-6) inner.rotation.y = Math.atan2(local.x, local.z);
  }

  /** vuelve a traducir las etiquetas visibles (cambio de idioma) */
  relabel() { this.labelsEl.innerHTML = ''; this.labelEls.clear(); if (this.lastFrame) this.updateLabels(this.lastFrame); }
}

/* ---------- flechas planas, como las del manual: ilustración negra dentro de la escena 3D ---------- */
/** borde y marca de los círculos «sí / no» (los mismos colores que «Antes de empezar») */
const SINO_OK = '#2f9e44', SINO_NO = '#c92a2a';
const arrowMaterial = new THREE.MeshBasicMaterial({ color: THEME.ink, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
function flatShape(pts: [number, number][]): THREE.Mesh {
  const s = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)));
  return new THREE.Mesh(new THREE.ShapeGeometry(s), arrowMaterial);
}
function makeArrow(a: ArrowAction): THREE.Group {
  const outer = new THREE.Group();
  const g = new THREE.Group();
  if (a.type === 'straight') {
    // cinta plana con punta triangular; gira sobre su eje para mirar siempre a la cámara
    const len = a.length ?? 0.13, th = (a.thickness ?? 0.0065) * 1.5, hl = 0.042, hw = th * 2.8, sl = len - hl;
    g.add(flatShape([[-th, 0], [th, 0], [th, sl], [hw, sl], [0, len], [-hw, sl], [-th, sl]]));
    g.userData.billboard = true;
  } else {
    // cinta curva plana (en el plano XY del nodo) con punta triangular
    const r = a.radius ?? 0.05, th = (a.thickness ?? 0.005) * 1.5;
    const a0 = (a.from ?? 0) * DEG, a1 = (a.to ?? 90) * DEG, ab = a0 + (a1 - a0) * 0.88;
    const N = 40, inner: [number, number][] = [], outerPts: [number, number][] = [];
    for (let i = 0; i <= N; i++) {
      const t = a0 + (ab - a0) * (i / N);
      inner.push([Math.cos(t) * (r - th), Math.sin(t) * (r - th)]);
      outerPts.push([Math.cos(t) * (r + th), Math.sin(t) * (r + th)]);
    }
    const hw = th * 2.8, c = Math.cos(ab), sn = Math.sin(ab);
    g.add(flatShape([...outerPts, [c * (r + hw), sn * (r + hw)], [Math.cos(a1) * r, Math.sin(a1) * r], [c * (r - hw), sn * (r - hw)], ...inner.reverse()]));
  }
  outer.add(g);
  outer.position.set(...a.at);
  if (a.rot) outer.rotation.set(a.rot[0] * DEG, a.rot[1] * DEG, a.rot[2] * DEG);
  return outer;
}

function makeFlatTool(a: ToolAction): THREE.Group {
  const g = makeFlat(a.icon, { size: a.size, flip: a.flip, tilt: a.tilt, hand: a.hand, pose: a.pose });
  g.position.set(...a.at);
  return g;
}
