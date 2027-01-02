// Puffy 3D puppets made from the user's dinosaur pictures (dino_rig.py): one smooth mesh per animal, bent by weights
import * as T from 'three';
import RIG0 from './dino_rig.json';
import RIGZ from './zodiac_rig.json';
const RIG = { ...RIG0, ...RIGZ };
const S = Math.sin, C = Math.cos, PI = Math.PI, dec = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), TL = new T.TextureLoader(), TC = {};
const tex = k => TC[k] ||= (t => (t.colorSpace = T.SRGBColorSpace, t.anisotropy = 1, t))(TL.load(TEX['dn_' + k]));
// makeDino(name): height 1 unit * k, feet at y = 0, looks to the left. pose: {walk, roar 0..1, tail, head, arm, blink}
export function makeDino(k, H = 3.4, depth = .17) {
  const r = RIG[k], n = r.nx + 1, m = r.ny + 1, N = n * m, z = dec(r.z), hd = dec(r.head), jw = dec(r.jaw), tl = dec(r.tail), LG = r.legs.map(l => ({ ...l, w: dec(l.w) })), WG = (r.wings || []).map(dec), AR = r.arms.map(l => ({ ...l, w: dec(l.w) }));
  const b = new Float32Array(N * 3), p = new Float32Array(N * 3), uv = new Float32Array(N * 2), ix = [], g = new T.BufferGeometry(); for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const q = j * n + i; b.set([(i / r.nx - .5) * r.w, 1 - j / r.ny, z[q] / 255 * depth], q * 3); uv.set([i / r.nx, 1 - j / r.ny], q * 2); }
  const near = (i, j) => { for (let a = -2; a <= 3; a++) for (let c = -2; c <= 3; c++) { const x = i + a, y = j + c; if (x >= 0 && y >= 0 && x < n && y < m && z[y * n + x] > 0) return true; } return false; }; for (let j = 0; j < m - 1; j++) for (let i = 0; i < n - 1; i++) if (near(i, j)) { const q = j * n + i; ix.push(q, q + n, q + 1, q + 1, q + n, q + n + 1); }
  g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setIndex(ix); const t = tex(k), mt = new T.MeshPhysicalMaterial({ map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: .42, color: 0xb4b4b4, roughness: .42, clearcoat: .55, clearcoatRoughness: .25, transparent: true, alphaTest: .03, side: T.DoubleSide }), o = new T.Mesh(g, mt); mt.forceSinglePass = true; o.frustumCulled = false; o.castShadow = true; o.receiveShadow = false; o.userData.noink = 1; o.customDepthMaterial = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, map: t, alphaTest: .5 });
  const G = new T.Group(), I = new T.Group(); I.add(o); I.scale.setScalar(H); G.add(I); const sil = new T.MeshBasicMaterial({ color: 0x24305e, alphaMap: null, map: t, transparent: true, alphaTest: .03, side: T.DoubleSide }); sil.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.a *= texture2D(map, vMapUv).a;'); };
  G.dark = d => { o.material = d ? sil : mt; }; G.w = r.w * H; G.mesh = o; const rot = (v, P, a, w) => { const x = v[0] - P[0], y = v[1] - P[1], c = C(a * w), s = S(a * w); v[0] = P[0] + x * c - y * s; v[1] = P[1] + x * s + y * c; };
  G.pose = (q = {}) => { const wk = q.walk, v = [0, 0, 0]; for (let i = 0; i < N; i++) { v[0] = b[i * 3]; v[1] = b[i * 3 + 1]; v[2] = b[i * 3 + 2]; const h = hd[i] / 255;
      if (jw[i]) rot(v, r.jp, q.jaw || 0, jw[i] / 255); for (const l of AR) if (l.w[i]) rot(v, l.p, (q.arm || 0), l.w[i] / 255);
      if (wk !== undefined) for (const l of LG) if (l.w[i]) { const a = wk + (l.ph ? PI : 0), w = l.w[i] / 255; rot(v, l.p, .2 * (q.step ?? 1) * S(a), w); v[1] += .065 * (q.step ?? 1) * Math.max(0, C(a)) * w; }
      if (q.flap !== undefined) WG.forEach(w => { if (w[i]) { const u = w[i] / 255; v[1] += .3 * u * S(q.flap - u * .7); v[2] += .12 * u * C(q.flap); } }); if (tl[i]) { const w = tl[i] / 255; rot(v, r.tp, (q.tail || 0), w * w * .6 + w * .4); v[2] -= .1 * w * w + (q.tailz || 0) * w * w; }
      if (h) { rot(v, r.hp, q.head || 0, h); v[2] += .05 * h; } const sq = q.sq || 0; v[0] *= 1 + sq * .5; v[1] *= 1 - sq; p.set(v, i * 3); } g.attributes.position.needsUpdate = true; g.computeVertexNormals(); };
  // ready-made life: o = {walk, roar}
  G.up = (t, o = {}) => { const ro = o.roar || 0, w = o.walk; G.pose({ flap: WG.length ? t * 6.5 : undefined, walk: k == 'plesiosaurus' ? t * 3 : w ? t * 7 : undefined, step: k == 'plesiosaurus' ? .5 : w || 0, tail: (o.tail || 0) + .16 * S(t * 3.1) + (w ? .1 * S(t * 7) : 0), tailz: .08 * S(t * 2.3), head: .045 * S(t * 2.1) - .2 * ro + (o.head || 0) + (w ? .03 * S(t * 14) : 0), jaw: (o.sing ? -.1 + .17 * Math.abs(S(t * 11)) : -.06 - .03 * S(t * 2.1)) + .2 * ro, arm: .18 * S(t * 4) - .35 * ro, sq: .012 * S(t * 3.2) }); I.position.y = w ? H * .018 * Math.abs(S(t * 7)) : 0; I.rotation.set(0, .2 * S(t * 1.1) + (o.ry || 0), 0); };
  G.fade = a => { sil.opacity = a; }; G.pose({}); return G; }
export const DSIZE = Object.fromEntries(Object.entries(RIG).map(([k, r]) => [k, r.w]));
