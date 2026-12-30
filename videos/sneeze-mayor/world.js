// world.js - own town, creatures and props for "sneeze mayor"
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export const PI = Math.PI;
export const rnd = (s) => { let a = s * 16807 % 2147483647 || 7; return () => (a = a * 16807 % 2147483647) / 2147483647; };
const col = new THREE.Color(), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), EU = new THREE.Euler();
// Batch: many coloured primitives -> one draw call
export class Batch {
  constructor() { this.g = []; }
  add(geo, color, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone(); g.applyMatrix4(M4.compose(new THREE.Vector3(x, y, z), Q.setFromEuler(EU.set(rx, ry, rz)), new THREE.Vector3(sx, sy, sz)));
    col.set(color); const n = g.attributes.position.count, c = new Float32Array(n * 3); for (let i = 0; i < n; i++) { c[i * 3] = col.r; c[i * 3 + 1] = col.g; c[i * 3 + 2] = col.b; }
    for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal') g.deleteAttribute(k);
    g.setAttribute('color', new THREE.BufferAttribute(c, 3)); this.g.push(g); return this;
  }
  box(c, w, h, d, x, y, z, r = .12, ry = 0, rx = 0, rz = 0) { return this.add(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w * .45, h * .45, d * .45)), c, x, y, z, rx, ry, rz); }
  cyl(c, r0, r1, h, x, y, z, seg = 20, rx = 0, ry = 0, rz = 0) { return this.add(new THREE.CylinderGeometry(r0, r1, h, seg), c, x, y, z, rx, ry, rz); }
  ball(c, r, x, y, z, sx = 1, sy = sx, sz = sx, a = 18, b = 12) { return this.add(new THREE.SphereGeometry(r, a, b), c, x, y, z, 0, 0, 0, sx, sy, sz); }
  mesh(o = {}) { const m = new THREE.Mesh(mergeGeometries(this.g), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .38, ...o })); m.castShadow = m.receiveShadow = true; return m; }
}
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
export const std = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .34, ...o });
const mk = (geo, m, x = 0, y = 0, z = 0) => { const k = new THREE.Mesh(geo, m); k.position.set(x, y, z); k.castShadow = true; k.receiveShadow = true; return k; };
const rb = (w, h, d, r = .12) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w * .45, h * .45, d * .45));

// ---------- town ----------
export function house(i, wall, roof, door, w = 7, h = 7) {
  const b = new Batch(); b.box(wall, w, h, 6, 0, h / 2, 0, .35); b.box('#fff6e6', w + .3, .5, 6.3, 0, .25, 0, .15);
  if (i % 3 === 0) { b.box(roof, w + .9, 1.2, 6.9, 0, h + .5, 0, .5); b.box(roof, w - 1, 1.1, 5, 0, h + 1.5, 0, .5); }
  else { const s = new THREE.Shape(); s.moveTo(-w / 2 - .6, 0); s.quadraticCurveTo(-w * .25, 1.6, 0, 3.4); s.quadraticCurveTo(w * .25, 1.6, w / 2 + .6, 0); s.closePath(); b.add(new THREE.ExtrudeGeometry(s, { depth: 6.2, bevelEnabled: true, bevelSize: .25, bevelThickness: .25, bevelSegments: 2, curveSegments: 8 }), roof, 0, h - .1, -3.1); b.box('#c96f4a', 1, 2, 1, w * .28, h + 2.4, -1, .15); }
  b.box('#fff', 1.9, 3.3, .3, 0, 1.65, 3.05, .2); b.box(door, 1.5, 3, .3, 0, 1.5, 3.16, .2); b.ball('#ffd34d', .12, .5, 1.5, 3.36);
  for (const [x, y] of [[-w * .32, 2.2], [w * .32, 2.2], [-w * .27, h - 1.9], [w * .27, h - 1.9]]) { b.box('#fff', 1.75, 1.75, .3, x, y, 3.05, .2); b.box('#9fdcff', 1.35, 1.35, .3, x, y, 3.13, .15); b.box('#fff', .12, 1.4, .3, x, y, 3.18, .04); if (y < 3) { b.box('#e8894a', 1.8, .4, .5, x, y - 1.05, 3.35, .12); for (let k = -2; k < 3; k++) b.ball(['#ff5d8f', '#ffd34d', '#ff8f3f'][(k + 4) % 3], .2, x + k * .34, y - .78, 3.4, 1, 1, 1, 8, 6); } }
  if (i % 2) { for (let k = 0; k < 6; k++) b.box(k % 2 ? '#fff' : door, (w - .6) / 6, .16, 1.5, -w / 2 + .3 + (k + .5) * (w - .6) / 6, 3.95, 3.8, .06, 0, .35); }
  return b.mesh();
}
export function buildTown() {
  const G = new THREE.Group(), houses = [];
  const ground = mk(new THREE.CircleGeometry(150, 48), std('#7ed957', { roughness: .8, envMapIntensity: .4 })); ground.rotation.x = -PI / 2; ground.castShadow = false; G.add(ground);
  const pl = canvasTex(1024, 1024, (g, w) => { g.fillStyle = '#f3dfc0'; g.fillRect(0, 0, w, w); const r = rnd(5); for (let k = 1; k < 17; k++) { const R = k * 31, n = 6 + k * 5; for (let j = 0; j < n; j++) { const a0 = (j + .06 + (k % 2) * .5) / n * PI * 2, a1 = (j + .94 + (k % 2) * .5) / n * PI * 2; g.strokeStyle = ['#ffe9c9', '#f8dcb4', '#fbe3c6', '#f2d2a8'][r() * 4 | 0]; g.lineWidth = 26; g.beginPath(); g.arc(w / 2, w / 2, R - 14, a0, a1); g.stroke(); } } });
  const plaza = mk(new THREE.CircleGeometry(21, 64), std('#fff', { map: pl, roughness: .55, envMapIntensity: .5 }), 0, .03, 0); plaza.rotation.x = -PI / 2; plaza.castShadow = false; G.add(plaza);
  const W = ['#ff8f8f', '#7cc8ff', '#ffd166', '#b79cff', '#7fe0b0', '#ffa8d5', '#ffb36b', '#8fe3e8', '#ff9f80', '#a6d86b', '#9fb4ff', '#ffc4dd'], Rf = ['#e0484f', '#2f7fd6', '#f07f2e', '#6d4fd0', '#1fa871', '#d9488f'], D = ['#2f86de', '#ff7a3c', '#6d4fd0', '#e0484f', '#ffb020', '#1fa871'];
  const N = 15; for (let i = 0; i < N; i++) { const a = (i / N) * PI * 2 + PI / N * 0 , back = Math.abs(((a + PI) % (2 * PI)) - PI) < .15; if (back) continue; const R = 27 + (i % 2) * 1.6, h = house(i, W[i % 12], Rf[i % 6], D[(i * 5) % 6], 7.6, 6.4 + (i * 37 % 5) * .8); h.position.set(Math.sin(a + PI) * R, 0, Math.cos(a + PI) * R); h.rotation.y = a; h.userData.r = i; G.add(h); houses.push(h); }
  // town hall at the back
  { const b = new Batch(); b.box('#fff3dc', 11, 9, 7, 0, 4.5, 0, .4); b.box('#ffd166', 12, 1, 8, 0, 9.2, 0, .3); b.box('#e0484f', 9, 1.6, 6, 0, 10.3, 0, .6); b.box('#fff3dc', 3.8, 6, 3.8, 0, 13, 0, .3); b.cyl('#e0484f', .1, 3.1, 3.6, 0, 17.6, 0, 4, 0, PI / 4); b.ball('#ffd34d', .4, 0, 19.6, 0); for (const x of [-4, -2, 2, 4]) { b.cyl('#fff', .42, .5, 7.4, x, 4, 4.2, 18); b.box('#ffd166', 1.3, .4, 1.3, x, 7.9, 4.2, .1); } b.box('#fff', 10.4, .8, 2, 0, 8.4, 4.1, .2); b.box('#7a4a2a', 2.4, 4.6, .3, 0, 2.3, 3.6, .2); b.box('#fff6e6', 11.5, .5, 3.2, 0, .25, 4.8, .15); b.cyl('#fff', 1.4, 1.4, .3, 0, 13.4, 1.95, 28, PI / 2); b.box('#333', .14, 1, .1, 0, 13.8, 2.15, .04); b.box('#333', .7, .14, .1, .3, 13.4, 2.15, .04); const m = b.mesh(); m.position.set(0, 0, -29); G.add(m); houses.push(m); }
  // trees, lamps, benches, hills
  { const b = new Batch(), r = rnd(11); for (let i = 0; i < 16; i++) { const a = (i + .5) / 16 * PI * 2, R = 22.4 + r() * .8, x = Math.sin(a) * R, z = Math.cos(a) * R; if (i % 2) { b.cyl('#a8693f', .3, .4, 2.4, x, 1.2, z, 10); const c = ['#4cc24a', '#63d358', '#37b05a'][i % 3]; b.ball(c, 1.5, x, 3.4, z); b.ball(c, 1.1, x + .9, 2.9, z + .3); b.ball(c, 1.1, x - .8, 3, z - .3); b.ball(c, .9, x, 4.6, z); } else { b.cyl('#4a5568', .12, .18, 5, x, 2.5, z, 10); b.ball('#fff2b0', .5, x, 5.3, z); b.cyl('#4a5568', .1, .55, .3, x, 5.8, z, 12); } }
    for (let i = 0; i < 11; i++) { const a = i / 11 * PI * 2, R = 80 + (i % 3) * 14; b.ball(['#8fe07a', '#6fcf68', '#a2e886'][i % 3], 22, Math.sin(a) * R, -6, Math.cos(a) * R, 1.3, .75, 1, 22, 14); }
    G.add(b.mesh({ envMapIntensity: .5 })); }
  // bunting between the lamps
  { const b = new Batch(), C = ['#ff5d6c', '#ffd34d', '#3fa9f5', '#7ed957', '#b079ff'], tri = new THREE.Shape(); tri.moveTo(-.42, 0); tri.lineTo(.42, 0); tri.lineTo(0, -.95); const tg = new THREE.ExtrudeGeometry(tri, { depth: .05, bevelEnabled: false }); let q = 0; for (let i = 0; i < 16; i += 2) { const a0 = (i + .5) / 16 * PI * 2, a1 = (i + 2.5) / 16 * PI * 2; for (let k = 0; k < 9; k++) { const u = (k + .5) / 9, x = (Math.sin(a0) * (1 - u) + Math.sin(a1) * u) * 22.4, z = (Math.cos(a0) * (1 - u) + Math.cos(a1) * u) * 22.4; b.add(tg, C[q++ % 5], x, 5.6 - Math.sin(u * PI) * 1.3, z, 0, (a0 + a1) / 2, 0); } } G.add(b.mesh({ side: THREE.DoubleSide })); }
  const clouds = []; { const r = rnd(3); for (let i = 0; i < 9; i++) { const b = new Batch(); for (let k = 0; k < 6; k++) b.ball('#ffffff', 4 + r() * 3, (k - 2.5) * 4.2, r() * 2, r() * 3, 1, .8, 1, 14, 10); const m = b.mesh({ roughness: 1, emissive: '#cfe8ff', emissiveIntensity: .35, envMapIntensity: .3 }); m.castShadow = m.receiveShadow = false; const a = -1.1 + i / 9 * PI * 2; m.position.set(Math.sin(a) * 105, 38 + r() * 26, -Math.cos(a) * 105); m.rotation.y = -a; G.add(m); clouds.push(m); } }
  const pedestal = new Batch().box('#cfd3da', 5, .8, 5, 0, .4, 0, .15).box('#b9bec8', 3.8, 1.6, 3.8, 0, 1.5, 0, .2).box('#cfd3da', 4.4, .5, 4.4, 0, 2.5, 0, .15).mesh(); pedestal.position.set(0, 0, -15); G.add(pedestal);
  return { G, houses, clouds, pedestal, ground, plaza };
}
export function buildSky() {
  const u = { a: { value: new THREE.Color() }, b: { value: new THREE.Color() }, stars: { value: 0 } };
  const m = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: u, vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec3 p;uniform vec3 a,b;uniform float stars;float h(vec3 q){q=fract(q*.1031);q+=dot(q,q.zyx+31.32);return fract((q.x+q.y)*q.z);}
void main(){float k=smoothstep(-.05,.65,p.y);vec3 c=mix(b,a,k);vec3 q=p*70.,i=floor(q);float r=h(i);float s=r>.985?smoothstep(.22,.0,length(fract(q)-.5)):0.;c+=stars*s*vec3(1.,.95,.8);gl_FragColor=linearToOutputTexel(vec4(c,1.));}` })); m.renderOrder = -1; m.frustumCulled = false; return { m, u };
}
// ---------- creatures ----------
export function makePuff() {
  const root = new THREE.Group(), g = new THREE.Group(); root.add(g);
  const base = '#ffa873', body = mk(new THREE.SphereGeometry(.66, 28, 20), std('#ff8f55', { roughness: .8 })); g.add(body);
  const cone = new THREE.ConeGeometry(.05, .3, 4, 1, true); { const n = cone.attributes.normal; for (let i = 0; i < n.count; i++) n.setXYZ(i, 0, 1, 0); }
  const n = 1500, im = new THREE.InstancedMesh(cone, std('#fff', { roughness: .75, side: THREE.DoubleSide }), n), r = rnd(9), up = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), c = new THREE.Color();
  for (let i = 0; i < n; i++) { const y = 1 - 2 * (i + .5) / n, a = i * 2.39996, s = Math.sqrt(1 - y * y); v.set(Math.cos(a) * s, y, Math.sin(a) * s); const face = v.z > .62 && Math.abs(v.x) < .62 && v.y > -.42 && v.y < .5; const d = v.clone().add(new THREE.Vector3((r() - .5) * .5, (r() - .5) * .5 - .15, (r() - .5) * .5)).normalize(); Q.setFromUnitVectors(up, d); const L = face ? .45 : .8 + r() * .7; M4.compose(v.clone().multiplyScalar(.66 + (face ? .015 : .07)), Q, new THREE.Vector3(1.25, L, 1.25)); im.setMatrixAt(i, M4); c.set(base).lerp(new THREE.Color(r() < .5 ? '#ffd0a0' : '#ff8240'), r() * .6); im.setColorAt(i, c); }
  im.castShadow = true; g.add(im);
  const blk = std('#1b1b22', { roughness: .1 }), wh = new THREE.MeshBasicMaterial({ color: '#fff' }), eyes = [], lids = [];
  for (const s of [-1, 1]) { const e = new THREE.Group(); e.position.set(s * .27, .1, .7); const b = mk(new THREE.SphereGeometry(.19, 20, 16), blk); b.scale.set(.85, 1.1, .5); e.add(b); const h = new THREE.Mesh(new THREE.SphereGeometry(.062, 10, 8), wh); h.position.set(-.05, .08, .085); e.add(h); const h2 = new THREE.Mesh(new THREE.SphereGeometry(.03, 8, 6), wh); h2.position.set(.06, -.07, .09); e.add(h2); g.add(e); eyes.push(e); const bl = mk(new THREE.SphereGeometry(.12, 12, 8), std('#ff7f8f')); bl.position.set(s * .47, -.13, .55); bl.scale.set(1, .6, .3); bl.rotation.y = s * .6; g.add(bl); }
  const mouth = new THREE.Group(); mouth.position.set(0, -.17, .77); const mm = new THREE.Mesh(new THREE.SphereGeometry(.15, 20, 14), new THREE.MeshBasicMaterial({ color: '#5a1a22' })); mm.scale.set(1, 1, .35); mouth.add(mm); const tg = new THREE.Mesh(new THREE.SphereGeometry(.1, 14, 10), new THREE.MeshBasicMaterial({ color: '#ff6f86' })); tg.scale.set(1, .6, .4); tg.position.set(0, -.075, .02); mouth.add(tg); g.add(mouth);
  const arms = [], feet = []; for (const s of [-1, 1]) { const a = new THREE.Group(); a.position.set(s * .7, -.05, .16); const m = mk(rb(.27, .74, .27, .12), std('#ff8248')); m.position.y = -.34; a.add(m); g.add(a); arms.push(a); const f = mk(rb(.34, .22, .46, .1), std('#ff8248')); f.position.set(s * .28, -.72, .14); g.add(f); feet.push(f); const ear = mk(new THREE.SphereGeometry(.2, 14, 10), std('#ff9d6b', { roughness: .7 })); ear.position.set(s * .44, .62, 0); g.add(ear); }
  const curl = mk(new THREE.TorusGeometry(.13, .045, 8, 16, PI * 1.5), std('#ff8248')); curl.position.set(0, .86, .1); g.add(curl);
  return { root, g, eyes, mouth, arms, feet, set({ open = 0, blink = 0, arm = 0, armL, sq = 1, scared = 0, look = 0 }) { for (const e of eyes) { e.scale.set(1 + scared * .15, Math.max(.08, 1 - blink) * (1 + scared * .2), 1); e.children[1].position.x = -.05 + look; e.children[1].visible = e.children[2].visible = blink < .5; } mouth.scale.set(open > .08 ? .85 + open * .5 : .55, open > .08 ? .35 + open * .95 : .13, 1); mouth.children[1].visible = open > .25; arms[1].rotation.z = .35 + arm; arms[0].rotation.z = -.35 - (armL ?? arm); g.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq)); } };
}
export function makeGoat() {
  const g = new THREE.Group(), w = std('#fdf8ee'), t = std('#e9d8bd'), k = std('#3a3338'), h = std('#c9a26b'); const body = mk(rb(1.7, 1.7, 2.6, .5), w, 0, 2.1, 0); g.add(body); const legs = [];
  for (const x of [-.5, .5]) for (const z of [-.85, .85]) { const l = new THREE.Group(); l.position.set(x, 1.4, z); l.add(mk(rb(.5, 1.2, .5, .15), w, 0, -.55, 0), mk(rb(.54, .35, .56, .12), k, 0, -1.22, .02)); g.add(l); legs.push(l); }
  const head = new THREE.Group(); head.position.set(0, 3.35, 1.45); head.add(mk(rb(1.25, 1.3, 1.2, .35), w), mk(rb(.95, .72, .6, .28), t, 0, -.28, .72)); for (const s of [-1, 1]) { head.add(mk(new THREE.SphereGeometry(.07, 8, 6), k, s * .17, -.16, 1.02)); const ear = mk(rb(.75, .3, .16, .08), w, s * .85, .22, -.1); ear.rotation.z = -s * .35; head.add(ear); const e = mk(new THREE.SphereGeometry(.21, 16, 12), std('#ffd34d', { roughness: .15 }), s * .36, .22, .56); e.scale.z = .5; head.add(e); const p = mk(rb(.24, .085, .06, .03), k, s * .36, .22, .665); head.add(p); const lid = mk(rb(.5, .22, .2, .08), w, s * .36, .42, .58); lid.rotation.z = -s * .12; head.add(lid); for (let i = 0; i < 4; i++) { const q = mk(new THREE.SphereGeometry(.19 - i * .03, 12, 8), h, s * (.32 + i * .08), .72 + i * .2, -.1 - i * i * .05); head.add(q); } }
  const jaw = mk(rb(.75, .22, .5, .1), t, 0, -.68, .7); head.add(jaw); const beard = mk(new THREE.ConeGeometry(.24, .4, 12), w, 0, -.94, .6); beard.rotation.x = PI; head.add(beard); const grass = new THREE.Group(); for (let i = 0; i < 4; i++) { const q = mk(new THREE.CapsuleGeometry(.04, .6, 3, 6), std('#4cc24a'), .3 + i * .1, -.52, 1); q.rotation.z = 1.1 + i * .22; grass.add(q); } head.add(grass); g.add(head);
  const tail = mk(rb(.3, .6, .25, .1), w, 0, 2.9, -1.35); tail.rotation.x = -.5; g.add(tail); const sash = mk(new THREE.TorusGeometry(1.03, .3, 4, 28), null); sash.visible = false; g.add(sash);
  return { root: g, head, jaw, legs, tail };
}
// ---------- sash ----------
export function sashTex(bg, edge, ink, txt = 0) { return canvasTex(1024, 128, (g) => { g.fillStyle = edge; g.fillRect(0, 0, 1024, 128); g.fillStyle = bg; g.fillRect(0, 14, 1024, 100); g.fillStyle = ink; g.font = '92px Lilita One'; g.textAlign = 'center'; g.textBaseline = 'middle'; if (txt) { g.translate(512, 68); g.scale(txt, 1); g.fillText('MAYOR', 0, 0); } }); }
export function wornSash(tex, blankTex) { // band clipped to the torso square, texture runs along the band
  const G = new THREE.Group(), a = Math.atan2(1.72, 1.72), mat = new THREE.MeshStandardMaterial({ map: tex, roughness: .3, side: THREE.DoubleSide }), blank = mat.clone();
  const mkF = (z, flip) => { const s = new THREE.Shape(); [[1.02, 2.02], [.34, 2.02], [-1.02, .72], [-1.02, -.02], [-.98, -.02], [1.02, 1.42]].forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); const g = new THREE.ShapeGeometry(s), p = g.attributes.position, uv = g.attributes.uv, c = Math.cos(.76), sn = Math.sin(.76); for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i) - 1.04, l = x * c + y * sn, w = -x * sn + y * c; uv.setXY(i, .5 + l / 4.6, .5 + w / .74); } const m = new THREE.Mesh(g, flip ? blank : mat); m.position.z = z; if (flip) { m.rotation.y = PI; } m.castShadow = true; return m; };
  G.add(mkF(.6), mkF(-.6, 1)); const side = mk(rb(.05, .74, 1.22, .02), std('#fff')); side.material = blank; side.position.set(-1.03, .35, 0); G.add(side); const top = mk(rb(.7, .05, 1.22, .02), blank, .68, 2.03, 0); { const uv = top.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getY(i), uv.getX(i)); } G.add(top); G.userData.mat = mat; G.userData.blank = blank; blank.map = blankTex; return G;
}
export function ribbonRing(tex) { const g = new THREE.CylinderGeometry(1, 1, .5, 48, 1, true); g.rotateY(PI); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: .3, emissive: '#fff', emissiveMap: tex, emissiveIntensity: .25 })); m.castShadow = true; return m; }
export { mk, rb };
