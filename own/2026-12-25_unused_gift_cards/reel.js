// "Starbucks made $222 million from unused gift cards" - five small sets, one story: drawer -> 100 drawers -> money next to Everest -> the cup -> the map -> the drawer opens again
export async function build(K, C) {
  const { THREE, P, E, at, lerp, clamp, mesh, mat, many, rng } = K, R = rng(9);
  const face = K.cardFace(), back = K.cardBack('$244', 'left on it'), live = K.cardBack('$244', 'left on it');

  // ---------- A: the cabinet ----------
  const A = K.stage({ bg: P.wall, key: [-7, 13, 15], look: [0, 1, 0], box: 11, power: 2.7, fill: .8 });
  A.scene.add(mesh(new THREE.PlaneGeometry(34, 34), new THREE.MeshStandardMaterial({ map: K.wallTex(), roughness: .95 }), 0, 5, -1.4, { cast: false }), mesh(new THREE.BoxGeometry(90, .4, 40), mat('#123D33', { roughness: .9 }), 0, -5.9, 15, { cast: false })); const dark = K.dimmer(A.scene);
  const cab = K.cabinet(10, 10, { card: face }), hero = 5, [hx, hy] = cab.pos(hero), pick = 54, [px, py] = cab.pos(pick); A.scene.add(cab);
  let order = []; for (let k = 0; order.length !== 43; k++) { const q = rng(100 + k), on = new Set([hero, pick]), free = i => !on.has(i) && !on.has(i - 10) && !on.has(i + 10); for (const i of [...Array(100).keys()].map(i => [q(), i]).sort((a, b) => a[0] - b[0]).map(x => x[1])) if (on.size < 43 && free(i)) on.add(i); order = [...on]; }   // 43 of 100, never two open ones on top of each other
  order.sort((a, b) => { const d = i => { const [x, y] = cab.pos(i); return Math.hypot(x - hx, y - hy); }; return d(a) - d(b); });
  const card = K.giftCard(face, live, .74), card2 = K.giftCard(face, back, .74); A.scene.add(card, card2);
  const later = K.tag('LATER'); A.scene.add(later); const setHero = (...a) => { cab.set(...a); later.position.set(hx, hy + .17, a[1] + .118); };
  const coinM = K.gold(), purse = many(K.coinGeo(.085, .018), coinM, 14); A.scene.add(purse);
  const CUT = C.w('the') - .06, T1 = C.w('forget'), CUT2 = T1 + .10, slam = C.e[0] + .02, out = C.s[1] - .10, c0 = [[hx + .55, 7.05, 5.55], [hx - .02, 5.42, .3]], far = [[-3.2, 3.4, 33.5], [0, 1.75, 0]];
  // where the card is while it hangs in the air (start and end of the reel are the same picture)
  const hang = (t, k = 0) => { card.position.set(hx + .17, 5.66 + .035 * Math.sin(t * 2.6), 2.05); card.rotation.set(-.30 + .05 * Math.sin(t * 2.1), .42 * Math.cos(t * 1.9 + k), -.10 + .04 * Math.sin(t * 1.7)); card.scale.setScalar(1); };
  function sceneA(t) {
    for (let i = 0; i < 100; i++) cab.set(i); card.visible = true; card2.visible = false; for (let i = 0; i < 14; i++) purse.put(i, [0, 0, 0], [0, 0, 0], 0);
    // 1: card -> drawer -> shut
    const down = at(t, T1 - .42, T1 + .20, E.in2), over = t < CUT ? 0 : 1, shut = at(t, slam - .16, slam, E.in3); hang(t); const p = card.position, r = card.rotation;
    p.set(lerp(p.x, hx, over), lerp(p.y, lerp(5.70, 5.54, at(t, CUT, T1 - .42, E.lin)), over), lerp(p.z, .52, over)); r.set(lerp(r.x, -1.15 - .20 * down + .05 * Math.sin(t * 5), over), lerp(r.y, .10 * Math.sin(t * 4), over), lerp(r.z, .06 * Math.sin(t * 6), over)); p.y = lerp(p.y, 4.20, down); p.z -= .92 * shut; if (t > slam) card.visible = false;
    setHero(hero, .95 * (1 - shut), 0, 0); card.bow.visible = true;
    { const q = Math.exp(-t * 2.7) * (1 - over), b = t - C.w('christmas') - .06, pop = b > 0 && b < .5 ? Math.exp(-b * 7) * Math.sin(b * 26) : 0; r.y += .95 * q * Math.sin(t * 8.5); r.z += .16 * q * Math.sin(t * 11) + .09 * pop; p.y += .10 * q * Math.sin(t * 9.5); card.bow.scale.setScalar(.74 * .20 * (1 + .38 * pop)); }
    // 2: hundred drawers, 43 have a card
    const a = C.w('fortythree'), b = C.we('adults'); order.forEach((i, n) => { const s = a - .05 + (b - a) * .92 * n / 42, k = at(t, s, s + .30, E.back); const u = t - C.w('unused') + .10 - n * .012, hop = u > 0 && u < .34 ? Math.sin(Math.PI * u / .34) : 0; if (t > s) (i === hero ? setHero : cab.set)(i, .62 * k + .10 * hop, clamp(k) * (.80 + .20 * Math.sin(t * 5 + n) + .5 * hop), clamp(k) + .34 * hop, i === pick && t > C.w('average') - .12); });
    const up = C.w('average') - .16, k1 = at(t, up, up + .62, E.io), k2 = at(t, C.w('two') - .10, C.w('two') + .34, E.io), go = at(t, C.e[1] - .10, C.e[1] + .14, E.in3);
    const sh = Math.max(0, 1 - Math.abs(t - slam - .06) / .22) * (t > slam - .02 ? 1 : 0) * .035;
    K.cam(A.cam, t, [[0, ...c0], [C.w('christmas'), [hx + .50, 6.92, 5.28], [hx + .02, 5.42, .3], E.sine], [CUT, [hx + .47, 6.86, 5.20], [hx + .03, 5.42, .3], E.lin], [CUT + .001, [hx - 2.10, 6.35, 3.95], [hx - .06, 5.40, .60], E.lin], [CUT2, [hx - 1.85, 6.22, 3.85], [hx + .02, 5.32, .50], E.sine], [CUT2 + .001, [hx + .10, 5.62, 5.05], [hx, 5.02, .5], E.lin], [slam, [hx + .06, 5.60, 4.55], [hx, 5.02, .4], E.in2], [out, [hx + .05, 5.60, 4.62], [hx, 5.02, .4]], [C.s[1] + .62, ...far, E.io], [C.e[1] + .2, [1.6, 2.7, 30.5], [0, 1.60, 0], E.lin]]);
    A.cam.position.y += sh * Math.sin(t * 90); A.cam.position.x += sh * .6 * Math.cos(t * 77); const u0 = up; dark.set(A.cam, 9, .50 * k1);
    if (t > u0) { const d = 5.2 - 3.4 * go, q = K.front(A.cam, d, 540, 1060 + 14 * Math.sin(t * 2.2)); card2.visible = true; card2.position.set(lerp(px, q.x, k1), lerp(py + .56, q.y, k1), lerp(.46, q.z, k1)); card2.quaternion.copy(A.cam.quaternion); card2.rotateX(-.06 * Math.sin(t * 2)); card2.rotateY(Math.PI * k2 + .18 * Math.sin(t * 1.7)); card2.rotateZ(.045 * Math.sin(t * 1.9)); card2.bow.visible = k2 < .5; card2.scale.setScalar(lerp(1, K.wide(A.cam, 5.2, 800) / .74, k1)); }
    return A;
  }

  // ---------- B: the money and the mountain ----------
  const sky = K.tex(16, 1024, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#12473B'); q.addColorStop(.45, '#1D5F50'); q.addColorStop(.80, '#5E9C8B'); q.addColorStop(1, '#A9CFC0'); g.fillStyle = q; g.fillRect(0, 0, w, h); });
  const B = K.stage({ bg: sky, key: [-14, 26, 22], look: [0, 9, 0], box: 17, power: 2.9, fill: .9, env: .35 }), X = 3.9, H = 6, BH = .345, NB = 58, HT = H * 96750 / 29032;     // column : mountain = 96,750 ft : 29,032 ft
  B.key.shadow.camera.far = 90; B.scene.add(mesh(new THREE.CylinderGeometry(60, 60, .4, 90), mat('#2F7462', { roughness: .95 }), 0, -.62, 0, { cast: false }));
  B.scene.fog = new THREE.Fog('#1D5F50', 20, 90); const stops = [[0, '#12473B'], [.45, '#1D5F50'], [.80, '#5E9C8B'], [1, '#A9CFC0']], skyAt = v => { let i = 0; while (i < 2 && v > stops[i + 1][0]) i++; return K.color(stops[i][1]).lerp(K.color(stops[i + 1][1]), clamp((v - stops[i][0]) / (stops[i + 1][0] - stops[i][0]))); };
  const plinth = mesh(new THREE.CylinderGeometry(1.35, 1.42, .21, 64), mat('#2C6153', { roughness: .7 }), X, -.105, 0); B.scene.add(plinth);
  const peaks = [0, 1, 2].map(k => { const m = K.mountain(H, 4.5, 11); m.position.set(-2.45, k * (H + .02) + (k ? .21 : 0), 0); m.rotation.y = .5 + k * 1.9; B.scene.add(m); return m; });
  const bun = many(K.bundleGeo(1.7, BH), K.bundleMats(), NB), strap = many(K.rbox(.30, BH + .012, 1.7 * .4255 + .02, .01, 1), mat(P.cream, { roughness: .8 }), NB); B.scene.add(bun, strap);
  const puff = (x, y, z, s) => { const g = new THREE.Group(), m = mat('#F2FAF6', { roughness: 1 }); for (const [a, b, c] of [[0, 0, 1], [1.0, -.14, .72], [-1.0, -.16, .68], [.4, .42, .7], [-.45, .30, .62]]) g.add(mesh(new THREE.SphereGeometry(c, 20, 14), m, a, b, 0, { cast: false })); g.position.set(x, y, z); g.scale.setScalar(s); g.scale.y *= .72; B.scene.add(g); return g; };
  const clouds = [puff(8.0, 6.9, -3, .85), puff(-8.6, 9.4, -4, .95), puff(8.2, 13.6, -4, .8), puff(-8.1, 16.6, -3, .75)];
  const rot = [...Array(NB)].map(() => (R() - .5) * .16), off = [...Array(NB)].map(() => (R() - .5) * .10);
  function sceneB(t) {
    const a = C.s[2] - .12, b = C.w('stack'), c = C.we('everest'), n1 = 9, drop = i => i < n1 ? a + .02 + (C.we('billion') - a) * i / n1 : lerp(b - .55, c - .30, E.out2((i - n1) / (NB - n1)));
    for (let i = 0; i < NB; i++) { const s = drop(i), k = at(t, s, s + (i < n1 ? .24 : .16), E.in2), y = (i + .5) * HT / NB, sq = i < n1 ? 1 + .22 * Math.max(0, 1 - Math.abs(t - s - .29) / .07) : 1; const on = t > s ? 1 : 0, yy = y + (1 - k) * (i < n1 ? 1.05 : lerp(2.0, .45, i / NB)), gr = i < n1 ? clamp((t - s) / .10) : 1; bun.put(i, [X + off[i], yy, off[(i * 7) % NB]], [0, rot[i] + (1 - k) * .5, 0], on ? [gr, 1 / sq * HT / NB / BH * gr, gr] : 0); strap.put(i, [X + off[i], yy, off[(i * 7) % NB]], [0, rot[i] + (1 - k) * .5, 0], on ? [gr, 1 / sq * HT / NB / BH * gr, gr] : 0); }
    const w3 = C.w('three'); peaks.forEach((m, k) => { const s = k ? w3 + .02 + (k - 1) * .30 + .22 : -1, q = k ? at(t, s, s + .34, E.back) : 1; m.visible = q > .01; m.scale.setScalar(Math.max(q, .001)); });
    clouds.forEach((g, i) => { const q = at(t, w3 - .20, w3 + .25, E.out3); g.visible = q > .01; g.scale.set(.85 * q, .61 * q, .85 * q); g.position.x = [8.0, -8.6, 8.2, -8.1][i] + .35 * (t - a) * (i % 2 ? 1 : -1) * .5; });
    const h = C.w('hundreddollar') - .25; K.cam(B.cam, t, [[a, [X - 1.7, 4.3, 9.6], [X, 2.35, 0]], [h, [X - 2.7, 5.9, 11.2], [X - .1, 3.05, 0], E.sine], [w3 + .50, [-6.0, 15.8, 61], [.45, 13.0, 0], E.io], [c + .5, [-2.6, 14.8, 58.5], [.45, 12.9, 0], E.lin]]);
    { const q = B.cam, D0 = q.position.length(); q.updateMatrixWorld(); const f = new THREE.Vector3(q.position.x, 0, q.position.z - 4000).project(q); B.scene.fog.color.copy(skyAt(clamp((1 - f.y) / 2))); B.scene.fog.near = D0 + 5; B.scene.fog.far = D0 + 48; } return B;
  }

  // ---------- C: the cup ----------
  const Q = K.stage({ bg: '#1A5143', key: [-6, 11, 8], look: [0, 1.6, 0], box: 6.5, power: 2.9, fill: .75, env: .5 });
  Q.scene.add(mesh(new THREE.PlaneGeometry(80, 60), mat('#1A5143', { roughness: .95 }), 0, 10, -9, { cast: false })); const tw = K.woodTex(8, [150, 98, 58]); tw.wrapS = tw.wrapT = THREE.RepeatWrapping; tw.repeat.set(3, 3);
  Q.scene.add(mesh(new THREE.CylinderGeometry(5.6, 5.6, .3, 96), new THREE.MeshStandardMaterial({ map: tw, roughness: .5 }), 0, -.15, 0)); const cup = K.paperCup(3.4); Q.scene.add(cup);
  const cg = K.coinGeo(.30, .07), heap = many(cg, coinM, 90), rain = many(cg, coinM, 40), spill = many(cg, coinM, 74), fill = mesh(new THREE.CylinderGeometry(1, 1, .1, 48), mat('#D79A1C', { metalness: .5, roughness: .5 }), 0, 0, 0, { cast: false }); Q.scene.add(heap, rain, spill, fill);
  const pour = K.giftCard(face, back, 1.95); Q.scene.add(pour);
  const hp = [...Array(90)].map((_, i) => { const r = Math.sqrt(R()) * 1.02, a = R() * 6.283; return [r, a, .34 * (1 - r * r / 1.1) + R() * .05, (R() - .5) * 1.0, (R() - .5) * 1.0, R() * 6]; });
  const sp = [...Array(74)].map((_, i) => { const a = i < 46 ? (R() - .5) * 2.5 + (R() < .5 ? -.35 : 3.5) : R() * 6.283, r = 1.62 + Math.pow(R(), 1.5) * 2.4; return { a, r, s: i / 74, y: .035 + (R() < .28 && r < 2.4 ? .07 : 0), rx: R() < .16 ? .35 : 0, rz: R() * 6, h: .5 + R() * .7 }; });
  function sceneC(t) {
    const a = C.s[3] - .10, s0 = C.w('starbucks') - .15, s1 = C.we('million') + .25, o0 = C.w('balances') - .30, end = C.e[3] + .2, lev = lerp(.7, 3.34, at(t, s0 + .1, s1, E.sine));
    const come = at(t, a, a + .62, E.out3), tip = at(t, C.w('it', 1) - .1, C.w('it', 1) + .5, E.io) , shk = t > s0 && t < end ? .035 : 0; pour.position.set(lerp(-5.6, -.72, come) + shk * Math.sin(t * 33), 5.35 + .05 * Math.sin(t * 2.3), .1); pour.rotation.set(-.12, .34, lerp(.20, -.62, tip) + shk * Math.sin(t * 41));
    fill.visible = t > s0 + .2; fill.scale.set(cup.radius(lev), 1, cup.radius(lev)); fill.position.y = lev - .05; const on = t > s0 + .15, wob = t < s1 ? .02 : 0;
    hp.forEach((q, i) => { const m = cup.radius(lev) - .27, r = q[0] * m; heap.put(i, [r * Math.cos(q[1]), lev + q[2] * at(t, s0 + .4, s1) + .03 + wob * Math.sin(t * 31 + i * 2), r * Math.sin(q[1])], [q[3], q[5] + t * .0, q[4]], on ? 1 : 0); });
    for (let i = 0; i < 40; i++) { const per = .50, u = ((t - s0) / per + (i * 17 % 40) / 40) % 1, live = t > s0 + .02 && t < end + .2 && (t - s0) - u * per >= 0, rr = R2[i], y = lerp(4.78, lev + .15, u * u * .55 + u * .45), sx = lerp(.22 + (rr[0] - .5) * .62, (rr[0] - .5) * 1.0, u); rain.put(i, [sx, y - .55 * (sx - .22) * (1 - u), (rr[1] - .5) * lerp(.2, .95, u)], [rr[2] * 6 + t * 7 * (rr[0] - .3), rr[3] * 6, t * 9 * (rr[1] - .5)], live && i < lerp(40, 15, at(t, s0, s1)) * 1.0 && y > lev + .1 ? Math.min(1, .3 + u * 3.2) : 0); }
    sp.forEach((q, i) => { const s = o0 + (end - o0 - .55) * q.s, d = .55 + q.r * .06, k = clamp((t - s) / d), r = lerp(1.25, q.r, k), y0 = 3.6, y = k < 1 ? y0 + q.h * 4 * k * (1 - k) * .9 - (y0 - q.y) * k * k : q.y; spill.put(i, [r * Math.cos(q.a), y, r * Math.sin(q.a)], k < 1 ? [k * 9, q.rz, k * 5] : [q.rx, q.rz, 0], t > s ? 1 : 0); });
    K.cam(Q.cam, t, [[a, [-3.0, 7.2, 17.4], [0, 4.55, 0]], [s0, [-2.4, 7.1, 17.0], [0, 4.55, 0], E.lin], [s1, [1.0, 7.9, 16.9], [0, 4.45, 0], E.sine], [end, [2.8, 7.5, 16.2], [0, 4.35, 0], E.sine]]); return Q;
  }
  const R2 = [...Array(60)].map(() => [R(), R(), R(), R()]);

  // ---------- D: the map ----------
  const D = K.stage({ bg: '#0F332A', key: [-7, 14, 5], look: [0, 0, 0], box: 7.5, power: 2.8, fill: .75, env: .38 }), map = await K.usmap(); map.rotation.x = -Math.PI / 2; D.scene.add(map, mesh(new THREE.PlaneGeometry(80, 80).rotateX(-Math.PI / 2), mat('#0F332A', { roughness: 1 }), 0, -.02, 0, { cast: false }));
  const S14 = ['Hawaii', 'Washington', 'Oregon', 'California', 'Montana', 'Colorado', 'Texas', 'New York', 'New Jersey', 'Connecticut', 'Rhode Island', 'Massachusetts', 'Vermont', 'Maine'], ctr = S14.map(s => map.center[s]), pay = many(K.coinGeo(.17, .055), coinM, 14 * 3), caCoins = many(K.coinGeo(.13, .042), coinM, 26); D.scene.add(pay, caCoins);
  const abb = Object.entries({ Washington: ['WA', .30, .05, 0], Oregon: ['OR', .30], California: ['CA', .30, -.10, .12], Montana: ['MT', .32], Colorado: ['CO', .30], Texas: ['TX', .42, .10, .04], 'New York': ['NY', .24, .04, .02], Maine: ['ME', .20] }).map(([s, [x, z, dx = 0, dy = 0]]) => { const m = K.decal(x, z); m.position.set(map.center[s][0] + dx, map.center[s][1] + dy, .176); map.state[s].add(m); return [s, m]; });
  const cj = [...Array(26)].map(() => [(R() - .5), (R() - .5), R() * 6, R()]);
  function sceneD(t) {
    const a = C.s[4] - .12, f = C.w('fourteen') - .05, g = C.w('left', 0), cash = C.w('cash'), ca = C.w('california') - .32, end = C.e[4] + .2, lift = at(t, C.s[4], C.s[4] + .55, E.sine), k15 = at(t, ca + .15, ca + .75, E.back);
    D.key.intensity = lerp(.55, 2.8, lift); D.scene.environmentIntensity = lerp(.14, .38, lift);
    S14.forEach((s, i) => { const u = f + i * .105, k = at(t, u, u + .26, E.back), c = at(t, u, u + .14, E.lin), w = s === 'California'; map.tint(s, c * (w ? 1 : 1 - .45 * at(t, ca, ca + .5))); map.state[s].position.z = .26 * k * (w ? 1 : 1 - .5 * at(t, ca, ca + .5)) + (w ? .75 * k15 : 0); });
    abb.forEach(([s, m]) => { m.visible = t > f + S14.indexOf(s) * .105 + .02; });
    ctr.forEach(([x, y], i) => { for (let j = 0; j < 3; j++) { const s = cash - .12 + i * .022 + j * .09, k = at(t, s, s + .34, E.in2), gone = S14[i] === 'California' && t > ca + .2; const tiny = i > 7 && i < 13, off = i && !tiny ? .30 : 0; pay.put(i * 3 + j, [x + (j - 1) * .035, .46 + j * .058 + (1 - k) * 1.5, -y + off + (j % 2) * .03], [(1 - k) * 4, j, (1 - k) * 2], t > s && !gone && !(tiny && j) ? (tiny ? .8 : 1) * Math.min(1, .2 + (t - s) * 9) * (1 - .999 * at(t, ca, ca + .35)) : 0); } });
    const [cx, cy] = map.center['California']; cj.forEach((q, i) => { const s = C.w('under') - .1 + i * .030, k = at(t, s, s + .36, E.in2), l = i / 26; caCoins.put(i, [cx + .02 + q[0] * .62 + q[1] * .25, 1.20 + .05 * (i % 4) + (1 - k) * 1.15, -cy + .03 + q[1] * .95 + q[0] * .50], [(1 - k) * 5 + (k < 1 ? 0 : (q[3] - .5) * .25), q[2], (1 - k) * 3], t > s ? Math.min(1, .2 + (t - s) * 9) : 0); });
    K.cam(D.cam, t, [[a, [-3.3, 11.2, 8.6], [-2.75, 0, -.75]], [f + .50, [-3.1, 10.4, 8.0], [-2.65, 0, -.75], E.sine], [f + 1.60, [3.0, 9.6, 7.6], [2.75, 0, -1.05], E.io], [Math.max(f + 2.45, g - .1), [0, 28.6, 16.9], [0, .2, -.35], E.io], [ca, [.3, 27.6, 16.4], [0, .2, -.30], E.lin], [ca + .95, [cx + 1.1, 7.2, -cy + 6.6], [cx + .22, .75, -cy - 1.05], E.io], [end, [cx + .7, 6.7, -cy + 6.2], [cx + .20, .75, -cy - 1.0], E.lin]]); return D;
  }

  // ---------- E: the drawer opens again; the last picture = the first picture ----------
  function sceneE(t) {
    const a = C.s[5] - .12, o = C.w('find') - .05, sp0 = C.w('spend') - .16, wk = C.we('week') - .05, ch = C.w('change') - .20, fin = ch + .62, k = at(t, o, o + .34, E.back), up = at(t, C.w('card') - .22, C.w('card') + .42, E.back); for (let i = 0; i < 100; i++) cab.set(i); card2.visible = false; dark.visible = false;
    setHero(hero, .95 * clamp(k, 0, 1.1), clamp(k) * (1 - at(t, C.dur - .8, C.dur - .2)), 0); hang(t - C.dur); const p = card.position, r = card.rotation, u = clamp(up, 0, 1.2), turn = at(t, sp0, sp0 + .42, E.io) + at(t, fin, fin + .45, E.io), side = clamp(turn > 1 ? 2 - turn : turn);
    card.visible = t > o + .1; p.set(lerp(hx, p.x, u), lerp(4.25, p.y, u) + .10 * Math.sin(Math.PI * at(t, ch - .06, ch + .24, E.lin)), lerp(.5, p.z, u) + .22 * side); r.set(lerp(-1.35, r.x, clamp(up)) * (1 - .5 * side), lerp(0, r.y, clamp(up)) * (1 - .55 * side) + Math.PI * turn, lerp(0, r.z, clamp(up)) * (1 - 1.4 * side)); card.bow.visible = Math.cos(r.y) > 0;
    const left = lerp(244, 3, at(t, sp0 + .30, wk, E.sine)); live.set(t > ch + .02 ? '$0' : '$' + Math.round(left), t > ch + .02 ? 'you got it in cash' : 'left on it');
    for (let i = 0; i < 14; i++) { const s = ch + i * .022, d = 1.0, q = clamp((t - s) / d), v = R2[i], x = hx + .15 + (v[0] - .5) * (.55 + 2.2 * q), z = 1.9 + q * (.6 + v[1] * .8), y = 5.45 + (1.15 + v[2] * .85) * q - 4.6 * q * q; purse.put(i, [x, y, z], [q * 11 + v[3] * 6, v[2] * 6, q * 7], t > s && q < 1 ? .95 : 0); }
    K.cam(A.cam, t, [[a, [hx + .9, 7.0, 9.6], [hx, 5.35, .2]], [C.w('card') + .1, [hx + .70, 7.0, 6.3], [hx + .13, 5.42, .3], E.io], [sp0 + .5, [hx + .12, 6.85, 5.95], [hx + .17, 5.42, .35], E.sine], [ch, [hx + .06, 6.8, 5.75], [hx + .17, 5.42, .35], E.lin], [C.dur, ...c0, E.sine]]); return A;
  }
  return t => K.show(t < C.e[1] + .09 ? sceneA(t) : t < C.s[3] - .12 ? sceneB(t) : t < C.s[4] - .12 ? sceneC(t) : t < C.s[5] - .12 ? sceneD(t) : sceneE(t));
}

// the small sounds, written next to the pictures they belong to
export function sounds(C) {
  const S = [], add = (t, f, db) => S.push({ t: +t.toFixed(3), f, db }), w = C.w, slam = C.e[0] + .02;
  add(.10, 'air:0.40', -19); add(w('christmas') + .05, 'shine', -20); add(w('the') - .20, 'air:0.36', -17); add(w('forget') - .30, 'air:0.46,0', -18); add(slam - .015, 'wood', -6);
  add(C.s[1] - .22, 'air:0.75,0', -15); { const a = w('fortythree') - .05, b = C.we('adults'); for (let n = 0; n < 43; n++) add(a + (b - a) * .92 * n / 42 + .05, 'tick:' + (1 + n * .013).toFixed(3), -18 + (n % 3 ? -2 : 0)); }
  for (let n = 0; n < 14; n++) add(w('unused') - .06 + n * .036, 'tick:' + (1.25 + n * .02).toFixed(2), -21);
  add(w('average') - .20, 'air:0.55', -16); add(w('two') - .08, 'air:0.30,0', -19); add(w('two') + .22, 'shine', -19);
  { const a = C.s[2] - .10, e = C.we('billion'); for (let i = 0; i < 9; i++) add(a + (e - a) * i / 9 + .24, 'thud:' + (.86 + i * .035).toFixed(2), -12); }
  const w3 = w('three'), h = w('hundreddollar') - .1; add(h, 'rise:' + (w3 + .20 - h).toFixed(2), -20); [67, 72, 76].forEach((m, i) => { add(w3 + .10 + i * .30, 'thud:' + (.7 + i * .12).toFixed(2), -12); add(w3 + .10 + i * .30, 'note:' + m, -15); });
  { const b = w('stack') - .5, c = C.we('everest') - .3; for (let i = 0; i < 26; i++) add(b + (c - b) * (1 - (1 - i / 26) ** 2) + .1, 'thud:' + (1.1 + i * .02).toFixed(2), -26); }
  const s0 = w('starbucks') - .15, end = C.e[3] + .1; add(C.s[3] - .14, 'air:0.60', -14); add(w('it', 1) - .1, 'air:0.40,0', -20); add(s0 + .22, 'coins:' + (end - s0 - .3).toFixed(2) + ',14,4,0.4', -19); add(C.we('million') + .02, 'bell', -13); add(w('balances') + .1, 'coins:' + (end - w('balances') - .3).toFixed(2) + ',8,9,0.3', -19);
  const f = w('fourteen') - .05, ca = w('california') - .32; add(C.s[4] - .02, 'hit', -15); [60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88, 91].forEach((m, i) => add(f + i * .105 + .03, 'note:' + m, -15 - i * .25)); add(f + 1.55, 'air:1.10,0', -17);
  add(w('cash') + .10, 'coins:0.45,26', -17); add(ca - .05, 'air:0.90', -14); add(ca + .42, 'thud:0.7', -11); add(w('under') + .18, 'coins:0.95,17', -17);
  const sp0 = w('spend') - .16, wk = C.we('week') - .05, ch = w('change') - .20; add(w('find') - .12, 'slide:0.34', -10); add(w('card') - .15, 'shine', -21); add(sp0, 'air:0.36', -18); for (let i = 0; i < 12; i++) add(sp0 + .34 + (wk - sp0 - .34) * i / 12, 'tick:' + (1.5 - i * .05).toFixed(2), -19);
  add(ch + .02, 'coins:0.55,20', -15); add(ch + .02, 'bell', -19); add(ch + .62, 'air:0.34,0', -21); return S;
}
