// Actors with two drawn poses (sore / healthy) as puffy 3D meshes (doctor_rig.py)
import * as T from 'three';
import RIG from './doctor_rig.json';
import { puffGeo } from './puff3d.js';
const S = Math.sin, C = Math.cos, PI = Math.PI, TL = new T.TextureLoader(), TC = {};
const tex = k => TC[k] ||= (t => (t.colorSpace = T.SRGBColorSpace, t.anisotropy = 1, t))(TL.load(TEX[k]));
export const ACT = Object.fromEntries(Object.entries(RIG).map(([k, r]) => [k, { w: Math.max(r.p[0].w, r.p[1].w), sore: r.sore }]));
export function makeActor(k, H = 4, which = [0, 1]) { const G = new T.Group(), I = new T.Group(); G.add(I); const sil = [], P = [0, 1].map(i => { if (!which.includes(i)) return null; const t = tex(`pa_${k}_${i}`), { g } = puffGeo(RIG[k].p[i], .2), m = new T.MeshStandardMaterial({ map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: .46, color: 0xb2b2b2, roughness: .5, transparent: true, alphaTest: .03, side: T.FrontSide }), o = new T.Mesh(g, m), s = new T.MeshBasicMaterial({ color: 0x2b2f63, map: t, transparent: true, alphaTest: .03 }); s.onBeforeCompile = q => { q.fragmentShader = q.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.a *= texture2D(map, vMapUv).a;'); }; sil.push(s); o.frustumCulled = false; o.castShadow = true; o.userData.noink = 1; o.customDepthMaterial = new T.MeshDepthMaterial({ depthPacking: T.RGBADepthPacking, map: t, alphaTest: .5 }); o.scale.setScalar(H); I.add(o); return { o, m, s }; });
  G.H = H; G.w = ACT[k].w * H; G.sore = ACT[k].sore; G.dark = (d, a = 1) => P.forEach(p => { if (p) { p.o.material = d ? p.s : p.m; p.s.opacity = a; p.o.castShadow = !d; } });
  // o: pose 0 sore / 1 healthy, talk, hop, tilt, sq, shiver
  G.up = (t, o = {}) => { const n = which.length == 1 ? which[0] : o.pose || 0; P.forEach((p, i) => p && (p.o.visible = i == n)); const sq = (o.sq || 0) + .012 * S(t * 2.9) + (o.talk || 0) * .03 * S(t * 20); I.scale.set(1 + sq * .7, 1 - sq, 1); I.position.set((o.shiver || 0) * .03 * S(t * 38), o.hop || 0, 0); I.rotation.set(0, .13 * S(t * 1.2), (o.tilt || 0) + .018 * S(t * 2.1)); }; G.up(0); return G; }
