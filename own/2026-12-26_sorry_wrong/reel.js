// "You're saying sorry wrong" - a plate with a heart falls and breaks. Three wrong sorries pull it together, and each time ONE word lands on it and breaks it again: BUT, YOU, FINE.
// The right sorry mends it with gold, sentence by sentence. In the end it goes to the one who is still waiting. Everything white stays below y 540, the words stand above it.
export async function build(K, C) {
  const { THREE, E, at, lerp, clamp, mesh, mat, rng } = K, w = C.w, we = C.we, BG = '#0A2224';
  const A = K.stage({ bg: BG, key: [-4.5, 8.5, 4.2], look: [0, 0, 0], power: 2.5, fill: .55, box: 4.6, env: .42, fog: [BG, 8.2, 15.5] }); A.key.shadow.radius = 6;
  const table = mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ map: K.tex(2048, 2048, (g, n) => { const q = g.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n * .135); q.addColorStop(0, '#2B7F7A'); q.addColorStop(.42, '#1D605E'); q.addColorStop(1, BG); g.fillStyle = q; g.fillRect(0, 0, n, n); }), roughness: .70, envMapIntensity: .6 }), 0, 0, 0, { cast: false }); table.rotation.x = -Math.PI / 2; A.scene.add(table);
  const Q = K.plate({ n: 11, seed: 9, face: K.plateFace({ heart: '#CF1420' }) }), H = new THREE.Group(); H.add(Q); A.scene.add(H); const warmL = new THREE.PointLight('#FFC070', 0, 9, 1.4); warmL.position.set(.6, 2.6, 1.4); A.scene.add(warmL);
  const red = mat('#E3202C', { roughness: .30, envMapIntensity: .9 }), BUT = await K.letters('BUT', { size: .65, depth: .44, m: red }), YOU = await K.letters('YOU', { size: .60, depth: .44, m: red }), FINE = await K.letters('FINE', { size: .585, depth: .44, m: red }); A.scene.add(BUT, YOU, FINE);
  const her = K.people(1, { shirts: ['#F3C24A'], skins: ['#E3B08A'], hairs: ['#3A2018'], buns: 0 }); her.dress(0, { bun: true }); A.scene.add(her);
  const chips = K.sparks(46, 5, { w: .011, g: 9, sp: 3.4 }); A.scene.add(chips);
  const dust = K.sparks(64, 11, { w: .013, g: 2.4, sp: 2.9 }); dust.material.color.set('#FFC24A'); A.scene.add(dust);

  // ---- the pieces: how far each one flies, how it lies ----
  const N = Q.bits.length, HP = [.16, .10], r = rng(17), B = Q.bits.map(b => { const [x, , z] = b.home, d = Math.hypot(x - HP[0], z - HP[1]) || .2, a = Math.atan2(z - HP[1], x - HP[0]) + (r() - .5) * .5; return { c: Math.cos(a), s: Math.sin(a), far: .20 + .24 * d + .22 * r(), ry: (r() - .5) * 1.25, rx: (r() - .5) * .26, rz: (r() - .5) * .26, hop: .16 + .42 * r(), T: .26 + .16 * r() }; }); B.forEach((q, i) => { q.lie = Q.bits[i].settle(q.rx * .3, q.rz * .3); });
  const order = Q.bits.map((b, i) => [Math.hypot(b.home[0], b.home[2]), i]).sort((p, q) => p[0] - q[0]).map(p => p[1]), rank = []; order.forEach((i, k) => { rank[i] = k; });
  const piece = (i, j, spread, hop = 0) => { const b = Q.bits[i], q = B[i], k = (1 - j) * spread, m = E.io(clamp(k / .5)); b.position.set(b.home[0] + q.c * q.far * k, lerp(b.home[1], q.lie[2], m) + hop, b.home[2] + q.s * q.far * k); b.rotation.set(q.lie[0] * m + hop * 1.3 * Math.sin(i * 2.1), q.ry * k + hop * .8 * Math.cos(i), q.lie[1] * m + hop * 1.3 * Math.cos(i * 3.7)); };
  const burst = (t, T, a, b, big = 1) => { const u = t - T; for (let i = 0; i < N; i++) { const k = E.out3(clamp(u / .50)), h1 = clamp(u / B[i].T), h2 = clamp((u - B[i].T) / (B[i].T * .55)); piece(i, 0, lerp(a, b, k), big * (B[i].hop * 4 * h1 * (1 - h1) + B[i].hop * .16 * 4 * h2 * (1 - h2))); } };       // from spread a to spread b
  const pull = (t, t0, t1, from, to = 1) => { for (let i = 0; i < N; i++) { const s = (t1 - t0) * .38 * rank[i] / N; const k = at(t, t0 + s, t0 + s + (t1 - t0) * .62, E.io) * to; piece(i, k, from, .05 * Math.sin(Math.PI * clamp(k))); } };
  const word = (G, t, T, { x = 0, z = .05, ry = 0, from = 4.6 } = {}) => { const u = t - T, f = .17; G.visible = u > -f; const y = u < 0 ? from * (1 - Math.pow(clamp((u + f) / f), 1.6)) : 0, sq = u >= 0 ? 1 - .16 * Math.exp(-u * 13) * Math.cos(u * 40) : 1.05; G.position.set(x, y, z); G.rotation.set(0, ry, 0); G.scale.set(1 + (1 - sq) * .5, sq, 1 + (1 - sq) * .5); G.children.forEach((c, n) => { c.position.y = u > 0 ? .05 * Math.max(0, Math.sin(clamp((u - .02 * n) / .22) * Math.PI)) : 0; c.rotation.set(0, 0, u > 0 ? .05 * Math.exp(-u * 6) * Math.sin(u * 26 + n * 2) : 0); }); };
  const shake = (t, T, a = .05) => { const u = t - T; return u > 0 && u < .5 ? [a * Math.exp(-u * 9) * Math.sin(u * 88), a * Math.exp(-u * 9) * Math.cos(u * 77)] : [0, 0]; };
  const cam = (t, T, a, keys) => { K.cam(A.cam, t, keys); const s = shake(t, T, a); A.cam.position.x += s[0]; A.cam.position.y += s[1]; };

  const HIT = .42, C0 = .98, C1 = Math.max(1.52, w('sorry', 0) + .06), s1 = C.s[1] - .10, tB = we('but', 0) - .02, s2 = C.s[2] - .08, tk = w('takes'), s3 = C.s[3] - .10, tY = we('you', 0) - .02, s4 = C.s[4] - .08, bl = w('blame') + .03, s5 = C.s[5] - .10, tF = we('fine', 0) - .03, s7 = C.s[7] - .08, OFF = w('ends') - .02, s8 = C.s[8] - .12, ON = w('try') - .02, s9 = C.s[9] - .10, s12 = C.s[12] - .14, s13 = C.s[13] - .12, END = C.dur;
  const g1 = [w('was') - .04, we('wrong', 1) + .02], g2 = [w('hurt') - .16, we('you', 1) + .04], g3 = [w('make') - .20, we('right') + .02], G3 = [g1, g2, g3], grp = k => k < 4 ? 0 : k < 8 ? 1 : 2;
  const joinAt = i => { const k = rank[i], g = grp(k), [a, b] = G3[g], q = (k - [0, 4, 8][g]) / 4; return a + (b - a) * .55 * q; };                        // when piece i starts to come in
  const seamAt = q => Math.max(joinAt(q.a), joinAt(q.b)) + .26, DONE = g3[1] + .12;
  const light = (key, warm) => { A.key.intensity = 2.5 * key; A.key.color.setRGB(1, lerp(.93, .84, warm), lerp(.86, .62, warm)); warmL.intensity = 6 * warm; A.scene.environmentIntensity = .42 * (.35 + .65 * key); };

  return t => {
    Q.whole.visible = t < HIT; Q.bits.forEach(b => { b.visible = t >= HIT; }); H.position.set(0, 0, 0); H.rotation.set(0, 0, 0); H.scale.setScalar(1); BUT.visible = YOU.visible = FINE.visible = false; her.set(0, { hide: true }); Q.seams.forEach(q => q.set(0)); chips.set(0); Q.goldM.emissiveIntensity = .16; dust.set(0); warmL.position.set(.6, 2.6, 1.4); light(1, 0);
    if (t < s1) {                                                                                                                                      // 1. it falls
      if (t < HIT) { const k = t / HIT; H.position.set(.05 * (1 - k), .84 * (1 - Math.pow(k, 1.5)), .16 * (1 - k)); H.rotation.set(lerp(.56, .06, k), lerp(-.30, 0, k), lerp(.20, .03, k)); }
      else burst(t, HIT, 0, 1); chips.set(t > HIT ? (t - HIT) * .9 : 0, .16, .10, .10, A.cam);
      if (t < C0) cam(t, HIT, .085, [[0, [.20, 4.7, 7.0], [0, .42, -.62]], [HIT, [.16, 4.6, 6.7], [0, .22, -.70], E.lin], [C0, [.10, 4.4, 6.2], [0, .04, -.78], E.out2]]);
      else if (t < C1) cam(t, 0, 0, [[C0, [-2.1, 1.45, 4.8], [.08, .40, -.25]], [C1, [-1.8, 1.30, 4.3], [.08, .38, -.25], E.lin]]);
      else cam(t, 0, 0, [[C1, [.08, 5.4, 2.20], [.02, 0, -.94]], [s1, [.05, 5.0, 1.95], [.02, 0, -.90], E.lin]]);
    } else if (t < s3) {                                                                                                                               // 2. I'm sorry, BUT ... takes it all back
      const back = .52 * at(t, tk - .02, tk + .62, E.out3); if (t < tB) pull(t, s1 - .05, tB - .06, 1); else burst(t, tB, .10, 1.10 + back, 1.1); word(BUT, t, tB); if (t > s2) { const u = clamp((t - tk + .04) / .16); BUT.position.y = .14 * Math.sin(Math.PI * u); } chips.set(t > tB ? (t - tB) * .9 : 0, 0, .1, .2, A.cam);
      if (t < s2) cam(t, tB, .10, [[s1, [.55, 4.9, 6.9], [0, .20, -.72]], [tB, [.40, 4.5, 6.5], [0, .24, -.66], E.lin], [s2, [.25, 4.0, 6.3], [0, .30, -.58], E.out2]]);
      else cam(t, tk + .12, .07, [[s2, [-2.7, 4.3, 5.3], [.26, .22, -.46]], [s3, [-2.3, 4.7, 5.9], [.24, .16, -.56], E.sine]]);
    } else if (t < s5) {                                                                                                                               // 3. YOU
      if (t < tY) pull(t, s3 - .05, tY - .06, 1.5); else burst(t, tY, .10, 1.22, 1.1); const low = t >= s4; word(YOU, t, tY, { ry: low ? 0 : .38, x: -.02 });
      if (t > bl - .20) { const u = clamp((t - bl + .20) / .20), v = t - bl, big = 1 + .05 * E.out2(u); YOU.scale.multiplyScalar(big); YOU.position.y = .42 * Math.sin(Math.PI * Math.pow(u, .8)); if (v > 0) for (let i = 0; i < N; i++) Q.bits[i].position.y += .13 * Math.max(0, Math.sin(Math.PI * clamp(v / .24))) * (i % 3 ? 1 : .5); } chips.set(t > tY ? (t - tY) * .9 : 0, 0, .1, .2, A.cam);
      if (!low) cam(t, tY, .10, [[s3, [3.0, 4.4, 5.9], [-.32, .20, -.62]], [tY, [2.8, 4.0, 5.8], [-.26, .26, -.54], E.lin], [s4, [2.5, 3.5, 5.7], [-.20, .32, -.46], E.out2]]);
      else cam(t, bl, .11, [[s4, [-3.2, .86, 5.1], [-.04, .36, 0]], [bl, [-3.15, .74, 5.2], [-.02, .37, 0], E.lin], [s5, [-3.1, .66, 5.2], [-.02, .38, 0], E.out2]]);
    } else if (t < s7) {                                                                                                                               // 4. FINE  (nobody even tries to mend it)
      if (t < tF) pull(t, s5 - .10, tF + .25, 1.2, .8); else burst(t, tF, .75, 1.32, 1.2); word(FINE, t, tF, { ry: -.30 }); chips.set(t > tF ? (t - tF) * .9 : 0, 0, .1, .2, A.cam); const d = at(t, OFF, OFF + .07, E.lin); light(lerp(1, .17, d), 0);
      cam(t, tF, .12, [[s5, [-2.7, 4.6, 6.1], [.28, .20, -.62]], [tF, [-2.6, 4.3, 5.9], [.26, .22, -.58], E.lin], [s7, [-2.1, 3.4, 6.2], [.18, .32, -.50], E.out2]]);
    } else if (t < s12) {                                                                                                                              // 5. still broken -> mended with gold
      const wm = at(t, ON, ON + .5, E.out2); light(lerp(.22, .92, wm), wm); let glow = 0;
      const fl = at(t, ON + .04, s9 + .25, E.io);                                                                                        // light on: the pieces rise a little, as if they were waiting for it
      for (let i = 0; i < N; i++) { const a = joinAt(i), k = at(t, a, a + .30, E.io); piece(i, k, 1.0, .07 * Math.sin(Math.PI * k) + fl * (1 - k) * (.12 + .045 * Math.sin(i * 1.7) + .012 * Math.sin(t * 3.1 + i * 2))); }
      { const u = t - w('still'), q = Q.bits[0]; if (u > 0 && fl < .02) { const g = .15 * Math.exp(-u * 1.9) * Math.sin(u * 12.5); q.rotation.z += g; q.rotation.x += .5 * g; q.position.y += Math.abs(g) * q.far * .62; } }                          // in the dark one half of the heart still rocks
      Q.seams.forEach(q => q.set(at(t, seamAt(q), seamAt(q) + .34, E.out2))); for (const g of G3) { const u = t - g[1]; if (u > 0) glow += Math.exp(-u * 3.2); } const fin = at(t, DONE - .15, DONE + .25, E.out2); Q.goldM.emissiveIntensity = .16 + .55 * glow + .20 * fin; dust.set(t > DONE - .06 ? .09 + (t - DONE + .06) * .60 : 0, 0, .30, 0, A.cam);
      if (t < s9) K.cam(A.cam, t, [[s7, [.34, 5.3, 2.05], [.12, 0, -.88]], [s8, [.12, 4.55, 1.72], [.08, 0, -.76], E.lin], [s9, [-.30, 4.25, 2.35], [.02, .04, -.72]]]);
      else if (t < g2[0] - .10) K.cam(A.cam, t, [[s9, [-.95, 2.9, 3.5], [-.03, .05, -.62]], [g2[0], [-.6, 3.0, 3.4], [.02, .05, -.62], E.lin]]);
      else if (t < g3[0] - .06) K.cam(A.cam, t, [[g2[0] - .10, [1.6, 2.7, 3.9], [.03, .05, -.45]], [g3[0], [1.25, 3.0, 4.0], [0, .05, -.48], E.lin]]);
      else K.cam(A.cam, t, [[g3[0] - .06, [.10, 4.9, 3.9], [0, 0, -.62]], [s12, [.04, 4.7, 4.7], [0, .05, -.62], E.io]]);
    } else {                                                                                                                                           // 6. no BUT, no FINE - and somebody waits
      for (let i = 0; i < N; i++) piece(i, 1, 1); Q.seams.forEach(q => q.set(1)); Q.goldM.emissiveIntensity = .34 + .08 * Math.sin(t * 5);
      if (t < s13) {
        light(.80, .55); const up = at(t, s12 - .05, s12 + .50, E.out3), bob = .02 * Math.sin((t - s12) * 2.4); warmL.position.set(lerp(-2.4, 2.4, at(t, s12, s13, E.sine)), 2.0, 2.4);
        const fall = (G, T, x, ry) => { const u = clamp((t - T) / .34), v = t - T - .34; G.visible = true; G.scale.setScalar(.46); G.position.set(x, v > 0 ? .035 * Math.max(0, Math.sin(clamp(v / .15) * Math.PI)) : 0, 1.45); G.rotation.set(-E.in2(u) * 1.52, ry, 0, 'YXZ'); G.children.forEach(c => { c.position.y = 0; c.rotation.set(0, 0, 0); }); };
        fall(BUT, w('but', 2) + .02, -.50, .10); fall(FINE, w('fine', 1) + .02, .50, -.10); H.scale.setScalar(.84); H.position.set(0, lerp(.30, 1.02, up) + bob, lerp(0, -.05, up)); H.rotation.set(lerp(.55, 1.24, up), .12 * Math.sin((t - s12) * 1.3) * up, 0, 'YXZ');
        K.cam(A.cam, t, [[s12, [.35, 2.7, 7.7], [0, .92, 0]], [s13, [-.15, 2.5, 7.3], [0, .94, 0], E.lin]]);
      } else {
        light(.74, .75); const tw = w('waiting'), tf = w('for'), go = at(t, C.s[13] + .10, tf + .22, E.io), turn = at(t, tw + .06, tw + .56, E.io), take = at(t, tf + .02, tf + .38, E.io), up = at(t, END - .74, END - .50, E.io), S = 1.22, b = .012 * Math.sin((t - s13) * 2.6); warmL.position.set(lerp(1.2, .5, go), 2.2, lerp(2.6, 1.0, go));
        H.scale.setScalar(.47); H.position.set(lerp(.50, .0, go), lerp(.14, .83, E.io(clamp(go * 1.05))) + b, lerp(2.2, -.84, go)); H.rotation.set(lerp(.45, 1.02, go), lerp(-.35, 0, go), 0, 'YXZ');
        her.set(0, { p: [0, 0, -1.45], ry: lerp(2.72, .0, turn), hx: lerp(.40, lerp(.16, .02, up), turn), hy: lerp(.12, 0, turn), eye: Math.abs(t - END + .70) < .05 ? .1 : 1, look: [0, lerp(-.55, .04, up)], brow: lerp(.8, .25, turn), smile: at(t, tf + .22, tf + .50), aL: [.98 * take, lerp(.16, .30, take)], aR: [.98 * take, lerp(.16, .30, take)], s: S });
        K.cam(A.cam, t, [[s13, [.75, 2.85, 7.3], [.05, 1.36, -.75]], [END, [.10, 2.45, 6.1], [0, 1.33, -1.05], E.sine]]);
      }
    }
    K.show(A);
  };
}

export function sounds(C) {
  const S = [], add = (t, f, db) => S.push({ t: +Math.max(0, t).toFixed(3), f, db }), w = C.w, we = C.we;
  add(0, 'air:.42,1', -15); add(.405, 'glass', -5.5); add(.415, 'thud:1', -9); add(.78, 'tinkle:1.1,3', -23);
  const slam = (T, a, k) => { add(a, 'slide:.40', -24); for (let i = 0; i < 5; i++) add(a + .22 + i * .085, 'tick:' + (1.05 + .05 * i).toFixed(2), -27); add(T - .24, 'air:.24,1', -17); add(T - .01, 'boom', -10 + k); add(T, 'thud:.8', -8 + k); add(T, 'glass', -12 + k); add(T + .28, 'tinkle:.8,' + (4 + k), -26); };
  slam(we('but', 0) - .02, C.s[1] - .05, 0); add(w('takes') - .02, 'slide:.55', -19); add(w('takes') + .12, 'thud:.7', -15);
  slam(we('you', 0) - .02, C.s[3] - .05, .5); add(w('blame') - .16, 'air:.20,1', -20); add(w('blame') + .03, 'boom', -12); add(w('blame') + .03, 'thud:.75', -8); add(w('blame') + .05, 'tinkle:.6,9', -22); slam(we('fine', 0) - .03, C.s[5] - .12, 1);
  add(w('ends') - .02, 'off:.7', -11); add(w('try') - .02, 'clunk:1.0', -17); add(w('try'), 'hum:3.0,.8', -38); for (const [d, q] of [[.06, 0], [.31, 3], [.56, 7], [.81, 11]]) add(w('still') + d, 'tick:' + (.82 + d * .1).toFixed(2), -19 - q); add(C.s[9] - 1.12, 'rise:1.1', -25);
  [['wrong', 1, 72], ['you', 1, 76], ['right', 0, 79]].forEach(([q, n, m], i) => { const e = we(q, n); add(e - .42, 'slide:.30', -27); add(e + .02, 'note:' + m, -14 + i); add(e + .02, 'tick:1.2', -22); }); add(we('right') + .10, 'shine', -19); add(we('right') + .05, 'note:84', -19);
  add(C.s[12] - .16, 'air:.55,1', -21); add(w('but', 2) + .36, 'thud:.7', -12); add(w('fine', 1) + .36, 'thud:.6', -11); add(w('waiting') - .30, 'air:.9,0', -26); add(we('yours') + .02, 'note:79', -18); add(we('yours') + .30, 'note:84', -19); return S;
}
