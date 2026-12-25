// Building blocks for our own explainer shorts (RULE 52): everything on screen is made here, nothing is borrowed.
// A reel is one file reel.js:  export async function build(K, C) { ... return t => K.show(sceneX, t) }
// C = cues: C.w("forget") = second at which this word is spoken, C.s[2] = start of line 3, C.e[2] = its end, C.dur = whole length.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export { THREE, RoundedBoxGeometry, mergeGeometries };

export const W = 1080, H = 1920;
export const P = { wall: '#1B5546', wall2: '#246B58', dark: '#0C2A23', wood: '#8B5630', wood2: '#6B3F22', red: '#D8212C', red2: '#A3131D', cream: '#FFF3DC', gold: '#FFC22E', yellow: '#FFD84A', mint: '#CFE8CF', bill: '#79B88A', bill2: '#3F8058', snow: '#F7FAF8', rock: '#6C8A86', white: '#FFFFFF', paper: '#F4F1EA' };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
export const E = { lin: k => k, in2: k => k * k, in3: k => k * k * k, out2: k => 1 - (1 - k) ** 2, out3: k => 1 - (1 - k) ** 3, out5: k => 1 - (1 - k) ** 5, io: k => k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2, sine: k => .5 - Math.cos(Math.PI * k) / 2,
  back: k => 1 + 2.70158 * (k - 1) ** 3 + 1.70158 * (k - 1) ** 2, bounce: k => { const n = 7.5625, d = 2.75; return k < 1 / d ? n * k * k : k < 2 / d ? n * (k -= 1.5 / d) * k + .75 : k < 2.5 / d ? n * (k -= 2.25 / d) * k + .9375 : n * (k -= 2.625 / d) * k + .984375; } };
export const at = (t, a, b, e = E.io) => e(clamp((t - a) / Math.max(1e-6, b - a)));          // 0..1 between two seconds
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// camera path: [[second, [x,y,z], [look x,y,z], ease?], ...]; between two keys the ease of the LATER key is used
export function cam(c, t, keys, drift = .0) {
  let i = 0; while (i < keys.length - 1 && t >= keys[i + 1][0]) i++;
  const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)], k = a === b ? 0 : at(t, a[0], b[0], b[3] || E.io), p = a[1].map((v, j) => lerp(v, b[1][j], k)), q = a[2].map((v, j) => lerp(v, b[2][j], k));
  c.position.set(p[0] + drift * Math.sin(t * .7), p[1] + drift * .5 * Math.sin(t * .9 + 1), p[2]); c.lookAt(...q);
}
export const color = h => new THREE.Color(h);

let R, ENV;
export function init() {
  R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); R.setPixelRatio(1); R.setSize(W, H, false);
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.toneMapping = THREE.NeutralToneMapping; R.toneMappingExposure = 1.0; document.body.appendChild(R.domElement);
  ENV = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture; return R;
}
export const canvas = () => R.domElement;
export const show = s => R.render(s.scene, s.cam);

// one stage = one scene with camera, warm key light with soft shadow, cool fill light
export function stage({ bg = P.wall, fov = 32, key = [-6, 10, 12], look = [0, 0, 0], power = 2.6, fill = .75, box = 12, env = .42, bias = -.0006, fog } = {}) {
  const scene = new THREE.Scene(); scene.background = typeof bg === 'string' ? color(bg) : bg; scene.environment = ENV; scene.environmentIntensity = env; if (fog) scene.fog = new THREE.Fog(fog[0], fog[1], fog[2]);
  const c = new THREE.PerspectiveCamera(fov, W / H, .05, 400), d = new THREE.DirectionalLight('#FFF0D2', power); d.position.set(...key); d.target.position.set(...look); d.castShadow = true; d.shadow.mapSize.set(2048, 2048); d.shadow.radius = 5; d.shadow.bias = bias; d.shadow.normalBias = .02;
  Object.assign(d.shadow.camera, { left: -box, right: box, top: box, bottom: -box, near: .5, far: 80 }); scene.add(d, d.target, new THREE.HemisphereLight('#E9FFF6', '#24382F', fill)); return { scene, cam: c, key: d };
}
export const mat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: color(c), roughness: .6, metalness: 0, ...o });
export const gold = () => mat(P.gold, { metalness: .55, roughness: .28 });
export function mesh(g, m, x = 0, y = 0, z = 0, o = {}) { const k = new THREE.Mesh(g, m); k.position.set(x, y, z); k.castShadow = o.cast !== false; k.receiveShadow = o.receive !== false; return k; }
export const rbox = (w, h, d, r = .04, s = 3) => new RoundedBoxGeometry(w, h, d, s, r);
export function tex(w, h, draw, srgb = true) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
export const font = (px, w = 800) => `${w} ${px}px Poppins`;

// many equal things: many(geometry, material, n) -> .put(i, position, rotation, scale)   (scale 0 = hidden)
export function many(g, m, n, cast = true) {
  const I = new THREE.InstancedMesh(g, m, n); I.castShadow = cast; I.receiveShadow = true; I.frustumCulled = false; const o = new THREE.Object3D();
  I.put = (i, p, r = [0, 0, 0], s = 1) => { o.position.set(...p); o.rotation.set(...r); if (typeof s === 'number') o.scale.setScalar(Math.max(s, 1e-5)); else o.scale.set(...s); o.updateMatrix(); I.setMatrixAt(i, o.matrix); I.instanceMatrix.needsUpdate = true; };
  for (let i = 0; i < n; i++) I.put(i, [0, 0, 0], [0, 0, 0], 0); return I;
}

// ---------- ready things ----------
export function woodTex(seed = 3, base = [146, 92, 52]) {
  return tex(512, 512, (g, w, h) => { const r = rng(seed); g.fillStyle = `rgb(${base})`; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 240; i++) { const y = r() * h, a = .04 + r() * .10, d = r() < .6; g.strokeStyle = d ? `rgba(60,30,12,${a})` : `rgba(255,214,160,${a * .7})`; g.lineWidth = .6 + r() * 3; g.beginPath(); const f = 1 + r() * 2, q = r() * 6; for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x / w * f * 3 + q) * 7); g.stroke(); } });
}
// a gift card of nobody: red, cream letters, golden ribbon. back = big number
export function cardFace(text = 'GIFT CARD') {
  return tex(1024, 640, (g, w, h) => { const q = g.createLinearGradient(0, 0, w, h); q.addColorStop(0, '#E92C36'); q.addColorStop(1, '#B4131E'); g.fillStyle = q; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(255,255,255,.055)'; for (let i = -6; i < 16; i++) { g.save(); g.translate(i * 110, 0); g.rotate(.35); g.fillRect(0, -200, 46, 1200); g.restore(); }
    const b = (x, y, ww, hh) => { const v = ww > hh ? g.createLinearGradient(0, y, 0, y + hh) : g.createLinearGradient(x, 0, x + ww, 0); v.addColorStop(0, '#E9A400'); v.addColorStop(.35, '#FFDF7A'); v.addColorStop(.7, '#FFC22E'); v.addColorStop(1, '#D18F00'); g.fillStyle = v; g.fillRect(x, y, ww, hh); };
    b(190, 0, 74, h); b(0, 196, w, 74); g.fillStyle = '#FFF3DC'; g.font = font(118); g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillText(text, 322, 540, 660); });
}
function drawBack(g, w, h, big, small) { const q = g.createLinearGradient(0, 0, w, h); q.addColorStop(0, '#E92C36'); q.addColorStop(1, '#B4131E'); g.fillStyle = q; g.fillRect(0, 0, w, h); g.fillStyle = '#2A0D10'; g.fillRect(0, 62, w, 104); g.fillStyle = '#FFE27A'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.font = font(268); g.fillText(big, w / 2, 440); g.fillStyle = '#FFF3DC'; g.font = font(64); g.fillText(small, w / 2, 548); }
// back of the card with the money that is on it; .set('$12', 'left on it') changes it while the film runs
export function cardBack(big = '$244', small = 'left on it') { const c = document.createElement('canvas'); c.width = 1024; c.height = 640; const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; let last = ''; t.set = (a, b = small) => { if (last === a + b) return; last = a + b; drawBack(g, 1024, 640, a, b); t.needsUpdate = true; }; t.set(big); return t; }
export function giftCard(front, back, w = 1.6, bow = true) {
  const G = new THREE.Group(), h = w * .625, s = new THREE.Shape(), r = w * .055, x = w / 2, y = h / 2; s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.quadraticCurveTo(x, -y, x, -y + r); s.lineTo(x, y - r); s.quadraticCurveTo(x, y, x - r, y); s.lineTo(-x + r, y); s.quadraticCurveTo(-x, y, -x, y - r); s.lineTo(-x, -y + r); s.quadraticCurveTo(-x, -y, -x + r, -y);
  const d = w * .022, body = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false, curveSegments: 10 }); G.add(mesh(body, mat(P.red2, { roughness: .4 }), 0, 0, -d / 2));
  const f = new THREE.ShapeGeometry(s, 10), uv = f.attributes.uv, p = f.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, p.getX(i) / w + .5, p.getY(i) / h + .5);
  const m1 = mesh(f, new THREE.MeshStandardMaterial({ map: front, roughness: .32, metalness: .05 }), 0, 0, d / 2 + .0015, { cast: false }), m2 = mesh(f, new THREE.MeshStandardMaterial({ map: back || front, roughness: .32, metalness: .05 }), 0, 0, -d / 2 - .0015, { cast: false }); m2.rotation.y = Math.PI; G.add(m1, m2);
  if (bow) { const B = new THREE.Group(), gm = gold(); gm.roughness = .34; gm.side = THREE.DoubleSide;
    for (const k of [-1, 1]) { const c = new THREE.CatmullRomCurve3([[0, 0, 0], [k * .55, .34, .16], [k * .98, .30, .26], [k * 1.0, -.10, .22], [k * .5, -.16, .1], [0, 0, 0]].map(v => new THREE.Vector3(...v))), t = new THREE.TubeGeometry(c, 40, .15, 10); const q = mesh(t, gm); q.scale.set(1, 1, 1.7); B.add(q);
      const tail = new THREE.CatmullRomCurve3([[0, 0, .04], [k * .26, -.36, .16], [k * .48, -.70, .06]].map(v => new THREE.Vector3(...v))), q2 = mesh(new THREE.TubeGeometry(tail, 20, .125, 10), gm); q2.scale.set(1, 1, 1.4); B.add(q2); }
    const kn = mesh(new THREE.SphereGeometry(.23, 24, 16), gm, 0, .02, .14); kn.scale.set(1, .9, .9); B.add(kn); B.scale.setScalar(w * .20); B.position.set(-w / 2 + w * .2217, h / 2 - h * .364, d / 2 + .004); G.add(B); G.bow = B; }
  return G;
}
// a cabinet of cols x rows drawers. .set(i, open 0..1, glow 0..1). cell (c, r): r = 0 is the top row
export function cabinet(cols = 10, rows = 10, { card, seed = 5 } = {}) {
  const G = new THREE.Group(), n = cols * rows, r = rng(seed), wt = woodTex(), wm = () => new THREE.MeshStandardMaterial({ map: wt, roughness: .5 }), pos = i => [(i % cols) - (cols - 1) / 2, (rows - 1) / 2 - (i / cols | 0), 0];
  const front = many(rbox(.945, .945, .11, .028, 3), wm(), n), inset = many(rbox(.80, .80, .03, .012, 2), wm(), n), plate = many(rbox(.40, .19, .03, .01, 2), mat('#D9A441', { metalness: .6, roughness: .35 }), n), paper = many(new THREE.BoxGeometry(.345, .135, .012), mat('#F6E9CC', { roughness: .9 }), n, false),
    knob = many(new THREE.SphereGeometry(.062, 18, 12), mat('#E0AC48', { metalness: .65, roughness: .28 }), n);
  const tray = many(mergeGeometries([new THREE.BoxGeometry(.03, .5, .95).translate(-.40, -.14, -.5), new THREE.BoxGeometry(.03, .5, .95).translate(.40, -.14, -.5), new THREE.BoxGeometry(.82, .03, .95).translate(0, -.375, -.5)]), mat('#C98B54', { roughness: .7 }), n);
  const lit = new THREE.MeshBasicMaterial({ color: color('#FFC64A') }), light = many(new THREE.BoxGeometry(.77, .02, .93).translate(0, -.35, -.5), lit, n, false);
  const gm = new THREE.MeshBasicMaterial({ map: tex(256, 256, (g, w) => { const q = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); q.addColorStop(0, 'rgba(255,200,84,.85)'); q.addColorStop(.35, 'rgba(255,176,56,.34)'); q.addColorStop(1, 'rgba(255,170,40,0)'); g.fillStyle = q; g.fillRect(0, 0, w, w); }), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }), halo = many(new THREE.PlaneGeometry(1, 1), gm, n, false); halo.receiveShadow = false; halo.renderOrder = 2;
  const c2 = card ? many(new THREE.BoxGeometry(.70, .44, .018), [0, 1, 2, 3, 4, 5].map(k => k === 4 ? new THREE.MeshStandardMaterial({ map: card, roughness: .35 }) : mat(P.red2)), n) : null;
  for (let i = 0; i < n; i++) { const k = .80 + r() * .34; for (const m of [front, inset]) m.setColorAt(i, new THREE.Color(k, k * (.96 + r() * .05), k * (.92 + r() * .06))); }
  const bw = cols + .5, bh = rows + .5, back = mesh(new THREE.BoxGeometry(bw, bh, 1.2), mat('#3A2110', { roughness: .8 }), 0, 0, -.68), rail = wm();
  G.add(back, mesh(rbox(bw + .5, .22, 1.6, .05), rail, 0, bh / 2 + .1, -.5), mesh(rbox(bw + .3, .30, 1.5, .05), rail, 0, -bh / 2 - .14, -.5), mesh(rbox(.2, bh, 1.3, .04), rail, -bw / 2, 0, -.6), mesh(rbox(.2, bh, 1.3, .04), rail, bw / 2, 0, -.6), front, inset, plate, paper, knob, tray, light, halo); if (c2) G.add(c2);
  G.pos = pos; G.n = n;
  G.set = (i, open = 0, glow = 0, cardUp = 0, hide = false) => { const [x, y] = pos(i), z = open; front.put(i, [x, y, z + .02]); inset.put(i, [x, y, z + .075]); plate.put(i, [x, y + .17, z + .095]); paper.put(i, [x, y + .17, z + .110]); knob.put(i, [x, y - .16, z + .14]);
    const o = open > .01; tray.put(i, [x, y, z], [0, 0, 0], o ? 1 : 0); light.put(i, [x, y, z], [0, 0, 0], o && glow > .02 ? 1 : 0); halo.put(i, [x, y + .40, .16], [0, 0, 0], glow * 1.75); if (c2) c2.put(i, [x, y - .10 + cardUp * .66, z - .16], [-.12, 0, 0], cardUp > .01 && !hide ? 1 : 0); };
  for (let i = 0; i < n; i++) G.set(i); return G;
}
// a bundle of hundred-dollar bills (a drawing of money, no portrait) and a growing column of them
export const billTop = () => tex(1024, 436, (g, w, h) => { g.fillStyle = '#CFE6CC'; g.fillRect(0, 0, w, h); g.strokeStyle = '#4E8C63'; g.lineWidth = 14; g.strokeRect(22, 22, w - 44, h - 44); g.lineWidth = 4; g.strokeRect(46, 46, w - 92, h - 92); g.fillStyle = '#8CC19A'; g.beginPath(); g.ellipse(w / 2, h / 2, 150, 150, 0, 0, 7); g.fill(); g.fillStyle = '#2F6B48'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = font(150); g.fillText('$', w / 2, h / 2 + 8); g.font = font(96); g.fillText('100', 170, 120); g.fillText('100', w - 170, h - 108); });
export function bundleGeo(w = 1.5, h = .3) { return rbox(w, h, w * .4255, .02, 2); }
export function bundleMats(w = 1.5) { const edge = tex(256, 64, (g, a, b) => { g.fillStyle = '#BFDDBF'; g.fillRect(0, 0, a, b); const r = rng(4); for (let y = 0; y < b; y += 2) { g.fillStyle = `rgba(${r() < .5 ? '48,104,70' : '245,255,245'},${.18 + r() * .34})`; g.fillRect(0, y, a, 1.2); } }), top = billTop(); const s = new THREE.MeshStandardMaterial({ map: edge, roughness: .85 }), t = new THREE.MeshStandardMaterial({ map: top, roughness: .8 }); return [s, s, t, t, s, s]; }
// a mountain on a round base, like a museum model; height h, half width r
export function mountain(h = 6, r = 4.2, seed = 11, snow = .52) {
  const N = 72, g = new THREE.PlaneGeometry(2 * r, 2 * r, N, N); g.rotateX(-Math.PI / 2); const p = g.attributes.position, R1 = rng(seed), tab = Array.from({ length: 512 }, () => R1()), ns = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j, f = (a, b) => tab[((a * 73 + b * 179) % 512 + 512) % 512], s = k => k * k * (3 - 2 * k); return lerp(lerp(f(i, j), f(i + 1, j), s(u)), lerp(f(i, j + 1), f(i + 1, j + 1), s(u)), s(v)); };
  const rid = (x, y) => { let a = 1, s = 0, k = 1; for (let o = 0; o < 4; o++) { s += a * (1 - Math.abs(2 * ns(x * k + 7.3 * o, y * k + 3.1 * o) - 1)); a *= .5; k *= 2.1; } return s / 1.875; };
  let top = 0; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z) / r, pk = (a, b, w, hh) => hh * Math.max(0, 1 - Math.hypot(x - a * r, z - b * r) / (w * r)), base = Math.max(pk(0, 0, .98, 1), pk(.40, .16, .56, .60), pk(-.36, .24, .58, .52), pk(.10, -.42, .52, .55)) * clamp((1 - d) * 5), y = base <= 0 ? 0 : Math.pow(base, 1.15) * (.50 + .66 * rid(x * .70 + 9, z * .70 + 4)) + Math.exp(-d * d * 90) * .10; p.setY(i, y); top = Math.max(top, y); }
  for (let i = 0; i < p.count; i++) { p.setY(i, p.getY(i) / top * h); const d = Math.hypot(p.getX(i), p.getZ(i)); if (d > r * .985) { p.setX(i, p.getX(i) / d * r * .985); p.setZ(i, p.getZ(i) / d * r * .985); p.setY(i, 0); } } const f = g.toNonIndexed(); f.computeVertexNormals(); const q = f.attributes.position, nn = f.attributes.normal, c = new Float32Array(q.count * 3), A = color(P.snow), B = color('#7E948F'), D = color('#46635C'), o = new THREE.Color();
  for (let i = 0; i < q.count; i += 3) { const y = (q.getY(i) + q.getY(i + 1) + q.getY(i + 2)) / 3 / h, up = nn.getY(i), k = clamp((y - snow + (up - .55) * .55) * 7); o.copy(D).lerp(B, clamp(y * 2.6)).lerp(A, k); for (let j = 0; j < 3; j++) o.toArray(c, (i + j) * 3); }
  f.setAttribute('color', new THREE.BufferAttribute(c, 3)); const G = new THREE.Group(), m = mesh(f, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85, flatShading: true })); G.add(m, mesh(new THREE.CylinderGeometry(r * 1.02, r * 1.06, h * .035, 64), mat('#2C6153', { roughness: .7 }), 0, -h * .0175, 0)); return G;
}
export function coinGeo(r = .3, h = .06) { const pts = [[0, h / 2 * .7], [r * .74, h / 2 * .7], [r * .80, h / 2], [r * .95, h / 2], [r, h / 2 * .6], [r, -h / 2 * .6], [r * .95, -h / 2], [r * .80, -h / 2], [r * .74, -h / 2 * .7], [0, -h / 2 * .7]].map(p => new THREE.Vector2(...p)).reverse(); return new THREE.LatheGeometry(pts, 28); }
// a paper cup of nobody (no logo)
export function paperCup(h = 3.4, r0 = .98, r1 = 1.36) {
  const G = new THREE.Group(), pr = [[0, .06], [r0 * .94, .06], [r0 * .94, 0], [r0, 0], [r1, h], [r1 + .07, h + .02], [r1 + .075, h + .09], [r1, h + .12], [r1 - .06, h + .06], [r0 - .06, .14], [0, .14]].map(p => new THREE.Vector2(...p)), m = mat('#FBF8F1', { roughness: .62 }); m.side = THREE.DoubleSide; G.add(mesh(new THREE.LatheGeometry(pr, 72), m));
  const rr = y => lerp(r0, r1, y / h) + .025, a = h * .27, b = h * .68, sl = new THREE.LatheGeometry([[rr(a), a], [rr(a) + .03, a], [rr(b) + .03, b], [rr(b), b]].map(p => new THREE.Vector2(...p)), 96), sm = new THREE.MeshStandardMaterial({ map: tex(1024, 64, (g, w, hh) => { g.fillStyle = '#B07A47'; g.fillRect(0, 0, w, hh); for (let x = 0; x < w; x += 8) { g.fillStyle = 'rgba(70,38,14,.22)'; g.fillRect(x, 0, 3, hh); } }), roughness: .9 }); sm.side = THREE.DoubleSide; G.add(mesh(sl, sm)); G.radius = y => lerp(r0, r1, clamp(y / h)) - .05; return G;
}
// the United States as separate blocks: M.state[name].position.z = how far it is lifted. Units: 10 = whole width
export async function usmap({ base = '#2D7461', edge = '#1E5244', depth = .16 } = {}) {
  const D = await (await fetch('lib/us_states.json')).json(), G = new THREE.Group(), S = 10 / 975, X = x => (x - 487.5) * S, Y = y => (305 - y) * S; G.state = {}; G.center = {};
  for (const [name, polys] of Object.entries(D)) { const g = new THREE.Group(); let best = 0;
    for (const p of polys) { const s = new THREE.Shape(p[0].map(q => new THREE.Vector2(X(q[0]), Y(q[1])))); for (const h of p.slice(1)) s.holes.push(new THREE.Path(h.map(q => new THREE.Vector2(X(q[0]), Y(q[1]))))); const e = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelThickness: .012, bevelSize: .010, bevelOffset: -.016, bevelSegments: 1, curveSegments: 1 }); g.add(mesh(e, g.mats || (g.mats = [mat(base, { roughness: .6 }), mat(edge, { roughness: .7 })])));
      let a = 0, cx = 0, cy = 0; const q = p[0]; for (let i = 0; i < q.length; i++) { const [x0, y0] = q[i], [x1, y1] = q[(i + 1) % q.length], k = x0 * y1 - x1 * y0; a += k; cx += (x0 + x1) * k; cy += (y0 + y1) * k; } if (Math.abs(a) > best) { best = Math.abs(a); G.center[name] = [X(cx / (3 * a)), Y(cy / (3 * a))]; } }
    g.mats[0].userData.base = color(base); g.mats[1].userData.base = color(edge); G.state[name] = g; G.add(g); }
  G.tint = (name, k, top = P.yellow, side = '#C98A12') => { const m = G.state[name].mats; m[0].color.copy(m[0].userData.base).lerp(color(top), k); m[1].color.copy(m[1].userData.base).lerp(color(side), k); };
  return G;
}
// a point in front of the camera: d = distance, px / py = place on the finished picture (1080 x 1920)
export function front(c, d, px = 540, py = 960) { c.updateMatrixWorld(); const h = Math.tan(c.fov * Math.PI / 360) * d, v = new THREE.Vector3((px / W * 2 - 1) * h * c.aspect, (1 - py / H * 2) * h, -d); return v.applyMatrix4(c.matrixWorld); }
// how wide (units) something must be at distance d to fill `px` pixels
export const wide = (c, d, px) => 2 * Math.tan(c.fov * Math.PI / 360) * d * c.aspect * px / W;
// a dark sheet between the set and whatever stands in front of it
export function dimmer(scene) { const m = mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshBasicMaterial({ color: '#04130F', transparent: true, opacity: 0, depthWrite: false }), 0, 0, 0, { cast: false, receive: false }); m.renderOrder = 5; scene.add(m); m.set = (c, d, k) => { m.visible = k > .003; m.material.opacity = k; m.position.copy(front(c, d)); m.quaternion.copy(c.quaternion); }; return m; }
// a wall with a soft pool of light, so that it is not one flat colour (the text still stands on an even area)
export const wallTex = (a = '#1E6450', b = '#0F382E') => tex(512, 512, (g, w) => { const q = g.createRadialGradient(w / 2, w * .5, 0, w / 2, w * .5, w * .62); q.addColorStop(0, a); q.addColorStop(1, b); g.fillStyle = q; g.fillRect(0, 0, w, w); });
// flat letters on a lying map block
export function decal(text, size = .3, fill = '#4A3300') { const t = tex(256, 128, (g, w, h) => { g.font = font(104); g.fillStyle = fill; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, w / 2, h / 2 + 6); }), m = new THREE.Mesh(new THREE.PlaneGeometry(size * 2, size), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); return m; }
// a printed paper label, w x h units
export function tag(text, w = .33, h = .125, fill = '#5A2A14') { const t = tex(512, Math.round(512 * h / w), (g, a, b) => { let px = b * .92; g.font = font(px); px *= Math.min(1, a * .92 / g.measureText(text).width); g.font = font(px); g.fillStyle = fill; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, a / 2, b / 2 + px * .06); }); return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: .9, polygonOffset: true, polygonOffsetFactor: -2 })); }
// a word that lives in the scene and always looks at the camera
export function label(text, { px = 120, fill = '#FFFFFF', size = 1, w8 = 800 } = {}) { const m = document.createElement('canvas').getContext('2d'); m.font = font(px, w8); const w = Math.ceil(m.measureText(text).width) + 24, h = Math.ceil(px * 1.35), t = tex(w, h, g => { g.font = font(px, w8); g.fillStyle = fill; g.textBaseline = 'middle'; g.textAlign = 'center'; g.fillText(text, w / 2, h / 2 + px * .04); }), s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthTest: false, toneMapped: false })); s.scale.set(size * w / h, size, 1); s.renderOrder = 9; s.base = [size * w / h, size]; s.pop = k => { s.scale.set(s.base[0] * k, s.base[1] * k, 1); s.visible = k > .01; }; return s; }
// ---------- little people (26 Dec 2026): our own toy figures, no real person. G.set(i, {...}) every frame; all fields optional
// p place of the feet, ry direction (0 = looks at +z), rx / rz whole body tilts (rx > 0 = falls forward), s size, hx / hy / hz head (hy > 0 = to his left hand side), aL / aR [forward, sideways] arms in rad, step = leg swing, eye 0..1 open, look [x, y] pupils -1..1, brow (+ worried, - angry), mouth 0..1 open, smile 0..1, blush 0..1, jacket true, hide
export function people(n, { shirts = ['#D9654F'], skins = ['#F1C7A3', '#C98F62', '#8A5A3B', '#E3B08A', '#6F452C'], hairs = ['#2B1B14', '#5A351E', '#1A1A22', '#A8672E', '#3A2A4A'], buns = 3, seed = 7, trousers = '#3B3F5C', jacketColor = '#FFB81C' } = {}) {
  const G = new THREE.Group(), r = rng(seed), w = (o = {}) => new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: .62, ...o }), V = (a) => a.map(p => new THREE.Vector2(...p));
  const prof = [[.02, .35], [.27, .35], [.325, .40], [.34, .50], [.335, .84], [.30, .97], [.22, 1.07], [.12, 1.13], [.02, 1.14]];
  const q = { body: many(new THREE.LatheGeometry(V(prof), 40), w({ roughness: .8 }), n), leg: many(new THREE.CapsuleGeometry(.085, .26, 6, 14).translate(0, -.17, 0), mat(trousers, { roughness: .8 }), 2 * n), shoe: many(new THREE.SphereGeometry(.115, 20, 14).scale(1, .62, 1.45).translate(0, -.36, .045), mat('#221C2B', { roughness: .45 }), 2 * n),
    arm: many(new THREE.CapsuleGeometry(.078, .36, 6, 14).translate(0, -.21, 0), w({ roughness: .8 }), 2 * n), hand: many(new THREE.SphereGeometry(.088, 18, 14).translate(0, -.47, 0), w(), 2 * n), head: many(new THREE.SphereGeometry(.315, 36, 26).scale(1, 1.02, .97), w(), n), hair: many(new THREE.SphereGeometry(.336, 36, 18, 0, Math.PI * 2, 0, Math.PI * .52).rotateX(-.50), w({ roughness: .85, side: THREE.DoubleSide }), n), bun: many(new THREE.SphereGeometry(.15, 20, 14).translate(0, .30, -.20), w({ roughness: .85 }), n),
    white: many(new THREE.SphereGeometry(.088, 20, 16).scale(1, 1.12, .55), mat('#FFFFFF', { roughness: .3 }), 2 * n, false), pup: many(new THREE.SphereGeometry(.047, 16, 12).scale(1, 1.1, .5), mat('#15121C', { roughness: .2 }), 2 * n, false), brow: many(new THREE.CapsuleGeometry(.017, .11, 4, 8).rotateZ(Math.PI / 2), w(), 2 * n, false),
    mouth: many(new THREE.SphereGeometry(.075, 18, 12).scale(1, 1, .35), mat('#4A1620', { roughness: .5 }), n, false), smile: many(new THREE.TorusGeometry(.085, .015, 8, 18, Math.PI * .8).rotateZ(Math.PI * 1.1), mat('#4A1620'), n, false), blush: many(new THREE.SphereGeometry(.062, 16, 10).scale(1, .62, .22), mat('#FF5C6A', { roughness: .8, transparent: true, opacity: .75 }), 2 * n, false),
    coat: many(new THREE.LatheGeometry(V([[.335, .34], [.362, .40], [.372, .50], [.365, .84], [.330, .985], [.245, 1.09], [.145, 1.15]]), 44, .42, Math.PI * 2 - .84), new THREE.MeshPhysicalMaterial({ color: jacketColor, metalness: .75, roughness: .34, side: THREE.DoubleSide, bumpScale: 1.2, clearcoat: .4 }), n) };
  G.add(...Object.values(q)); G.parts = q; const M = THREE.Matrix4, root = new M(), hm = new M(), t1 = new M(), t2 = new M(), eu = new THREE.Euler(), qu = new THREE.Quaternion(), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);
  const loc = (x, y, z, a = 0, b = 0, c = 0, sx = 1, sy = sx, sz = sx, o = 'YXZ') => new M().compose(v1.set(x, y, z), qu.setFromEuler(eu.set(a, b, c, o)), v2.set(Math.max(sx, 1e-4), Math.max(sy, 1e-4), Math.max(sz, 1e-4)));
  const put = (m, i, a, b) => { m.setMatrixAt(i, t1.multiplyMatrices(a, b)); m.instanceMatrix.needsUpdate = true; }, C1 = new THREE.Color(), col = (m, i, c) => { m.setColorAt(i, C1.set(c)); m.instanceColor.needsUpdate = true; };
  G.look = [...Array(n)].map((_, i) => ({ shirt: shirts[i % shirts.length], skin: skins[Math.floor(r() * skins.length)], hair: hairs[Math.floor(r() * hairs.length)], bun: buns && i % buns === 1 }));
  G.dress = (i, o = {}) => { const L = Object.assign(G.look[i], o); col(q.body, i, L.shirt); col(q.head, i, L.skin); col(q.hair, i, L.hair); col(q.bun, i, L.hair); for (const k of [0, 1]) { col(q.arm, 2 * i + k, L.sleeve || L.shirt); col(q.hand, 2 * i + k, L.skin); col(q.brow, 2 * i + k, L.hair); } }; for (let i = 0; i < n; i++) G.dress(i);
  G.root = i => G.roots[i]; G.roots = [...Array(n)].map(() => new M());
  G.set = (i, { p = [0, 0, 0], ry = 0, rx = 0, rz = 0, s = 1, hx = 0, hy = 0, hz = 0, aL = [0, .16], aR = [0, .16], step = 0, eye = 1, look = [0, 0], brow = 0, mouth = 0, smile = 0, blush = 0, jacket = false, hide = false } = {}) => {
    root.copy(loc(...p, rx, ry, rz, hide ? 1e-4 : s)); G.roots[i].copy(root); const L = G.look[i], bob = Math.abs(step) * .05; put(q.body, i, root, loc(0, -bob, 0)); put(q.coat, i, root, loc(0, -bob, 0, 0, 0, 0, jacket ? 1 : 0)); const sl = jacket ? jacketColor : (L.sleeve || L.shirt); if (L.on !== sl) { L.on = sl; col(q.arm, 2 * i, sl); col(q.arm, 2 * i + 1, sl); }
    for (const k of [0, 1]) { const d = k ? 1 : -1, a = k ? aL : aR, lm = loc(d * .145, .425 - bob, 0, d * step), am = loc(d * .285, 1.0 - bob, 0, -a[0], 0, d * a[1], 1, 1, 1, 'ZXY'); put(q.leg, 2 * i + k, root, lm); put(q.shoe, 2 * i + k, root, lm); put(q.arm, 2 * i + k, root, am); put(q.hand, 2 * i + k, root, am); }
    hm.multiplyMatrices(root, loc(0, 1.40 - bob, 0, hx, hy, hz)); put(q.head, i, hm, loc(0, 0, 0)); put(q.hair, i, hm, loc(0, .015, -.01)); put(q.bun, i, hm, loc(0, 0, 0, 0, 0, 0, L.bun ? 1 : 0)); put(q.mouth, i, hm, loc(0, -.135, .275, .35, 0, 0, mouth > .02 ? .75 + .25 * mouth : 0, mouth > .02 ? mouth : 0, 1)); put(q.smile, i, hm, loc(0, -.085, .292, .22, 0, 0, smile > .02 && mouth <= .02 ? smile : 0));
    for (const k of [0, 1]) { const d = k ? 1 : -1; put(q.white, 2 * i + k, hm, loc(d * .115, .035, .262, -.08, d * .40, 0, 1, Math.max(eye, .08), 1)); put(q.pup, 2 * i + k, hm, loc(d * .115 + d * .012 + .032 * look[0], .035 + .042 * look[1] * Math.min(1, eye), .306, -.08, d * .30, 0, 1, Math.max(eye, .08) > 1 ? 1 : Math.max(eye, .08), 1)); put(q.brow, 2 * i + k, hm, loc(d * .118, .165 + .03 * Math.max(0, eye - 1) + .02 * Math.abs(brow), .275, 0, d * .40, -d * .42 * brow)); put(q.blush, 2 * i + k, hm, loc(d * .185, -.075, .235, 0, d * .62, 0, blush > .02 ? blush : 0)); } };
  for (let i = 0; i < n; i++) G.set(i); return G;
}
// place of something that a figure carries: x, y, z in his own space (tray: 0, .93, .60)
export const held = (G, i, x, y, z, rx = 0, ry = 0, rz = 0) => new THREE.Matrix4().multiplyMatrices(G.roots[i], new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(1, 1, 1)));
// n beams of light with their pools on the floor; .set(i, [x, z], brightness 0..1, width, beam in the air 0..1)
export function beams(n, { h = 3.4, r = .95, tint = '#FFE9B0', gain = 1 } = {}) {
  const G = new THREE.Group(), bt = tex(8, 256, (g, w, hh) => { const q = g.createLinearGradient(0, 0, 0, hh); q.addColorStop(0, 'rgb(0,0,0)'); q.addColorStop(.35, 'rgb(18,18,18)'); q.addColorStop(1, 'rgb(92,92,92)'); g.fillStyle = q; g.fillRect(0, 0, w, hh); }), pt = tex(256, 256, (g, w) => { const q = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); q.addColorStop(0, 'rgb(150,150,150)'); q.addColorStop(.80, 'rgb(120,120,120)'); q.addColorStop(.93, 'rgb(38,38,38)'); q.addColorStop(1, 'rgb(0,0,0)'); g.fillStyle = q; g.fillRect(0, 0, w, w); });
  const m = t => new THREE.MeshBasicMaterial({ map: t, color: '#ffffff', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false }), c = many(new THREE.CylinderGeometry(r * .42, r, h, 48, 1, true).translate(0, h / 2, 0), m(bt), n, false), f = many(new THREE.CircleGeometry(r * 1.06, 48).rotateX(-Math.PI / 2), m(pt), n, false), C1 = new THREE.Color(), T0 = new THREE.Color(tint);
  for (const k of [c, f]) { k.receiveShadow = false; k.renderOrder = 3; } G.add(c, f); G.set = (i, [x, z], k = 1, w = 1, air = 1) => { C1.copy(T0).multiplyScalar(k * gain); f.setColorAt(i, C1); C1.multiplyScalar(air); c.setColorAt(i, C1); c.instanceColor.needsUpdate = f.instanceColor.needsUpdate = true; c.put(i, [x, .02, z], [0, 0, 0], k > .004 ? [w, 1, w] : 0); f.put(i, [x, .012 + i * .0004, z], [0, 0, 0], k > .004 ? w : 0); }; return G;
}
// a picture on the chest of one figure (a curved sheet): add to the scene, .follow(G, i)
export function chest(t, { w = 1.35, h = .46, y = .69 } = {}) { const m = new THREE.Mesh(new THREE.CylinderGeometry(.349, .352, h, 32, 1, true, -w / 2, w), new THREE.MeshStandardMaterial({ map: t, transparent: true, roughness: .8 })); m.matrixAutoUpdate = false; m.follow = (G, i, on = true) => { m.visible = on; m.matrix.copy(held(G, i, 0, y, 0)); }; return m; }
