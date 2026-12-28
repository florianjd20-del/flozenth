// "Circe" – 3D-Musikvideo-Szene (three.js). Eine durchgehende Kamerafahrt:
// Meer im roten Nebel -> Insel -> Tempel -> Zaubertrank-Schale -> Vase -> Aufstieg.
// window.renderAt(sec) rendert ein Bild für die Zeit sec (deterministisch).
import * as THREE from 'three';

const W = 720, H = 1280;
const BEAT = 60 / 129.2, PHASE = 0.44;
const puls = (s, b = 0.12) => (s < PHASE ? 0 : Math.exp(-((s - PHASE) % BEAT) / b));

// Deterministischer Zufall
let seed = 7;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x3a0610, 0.018);
const camera = new THREE.PerspectiveCamera(50, W / H, 0.1, 600);

// ---------- Himmel mit Verlauf und tief stehender Sonne ----------
const sky = new THREE.Mesh(
  new THREE.SphereGeometry(400, 32, 16),
  new THREE.ShaderMaterial({
    side: THREE.BackSide, fog: false, depthWrite: false,
    uniforms: { sonne: { value: new THREE.Vector3(0, 0.06, -1).normalize() } },
    vertexShader: 'varying vec3 v; void main(){ v = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec3 v; uniform vec3 sonne;
      void main(){
        float h = clamp(v.y*1.6, 0., 1.);
        vec3 oben = vec3(0.10,0.0,0.03), horiz = vec3(0.95,0.18,0.16);
        vec3 c = mix(horiz, oben, pow(h, 0.55));
        float d = max(dot(normalize(v), sonne), 0.);
        c += vec3(1.0,0.45,0.35)*pow(d, 400.)*2.5 + vec3(0.9,0.2,0.2)*pow(d, 12.)*0.5;
        gl_FragColor = vec4(c,1.);
      }`,
  })
);
scene.add(sky);
{
  const pm = new THREE.PMREMGenerator(renderer);
  const himmelSzene = new THREE.Scene();
  himmelSzene.add(sky.clone());
  scene.environment = pm.fromScene(himmelSzene, 0.02).texture;
  scene.environmentIntensity = 0.55;
}

// ---------- Licht ----------
scene.add(new THREE.HemisphereLight(0xff8a8a, 0x200008, 0.55));
const sonnenlicht = new THREE.DirectionalLight(0xff6a50, 2.2);
sonnenlicht.position.set(0, 20, -120);
scene.add(sonnenlicht);
const fuellLicht = new THREE.DirectionalLight(0xffc0c0, 0.5);
fuellLicht.position.set(30, 40, 60);
scene.add(fuellLicht);

// ---------- Meer (animierte Wellen) ----------
const meerGeo = new THREE.PlaneGeometry(500, 500, 150, 150);
meerGeo.rotateX(-Math.PI / 2);
const meerBasis = meerGeo.attributes.position.array.slice();
const meer = new THREE.Mesh(meerGeo, new THREE.MeshStandardMaterial({
  color: 0x3a0610, metalness: 0.75, roughness: 0.28, flatShading: true,
}));
scene.add(meer);
function wellen(s) {
  const p = meerGeo.attributes.position.array;
  for (let i = 0; i < p.length; i += 3) {
    const x = meerBasis[i], z = meerBasis[i + 2];
    p[i + 1] = Math.sin(x * 0.15 + s * 1.4) * 0.35 + Math.sin(z * 0.22 - s * 1.1) * 0.3 + Math.sin((x + z) * 0.4 + s * 2.3) * 0.12;
  }
  meerGeo.attributes.position.needsUpdate = true;
  meerGeo.computeVertexNormals();
}

// ---------- Insel ----------
const fels = new THREE.MeshStandardMaterial({ color: 0x4a1418, roughness: 0.95, flatShading: true });
const inselGeo = new THREE.IcosahedronGeometry(30, 3);
{
  const p = inselGeo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const v = new THREE.Vector3().fromBufferAttribute(p, i);
    const n = 1 + (rnd() - 0.5) * 0.12;
    v.multiplyScalar(n);
    v.y = v.y > 0 ? Math.min(v.y * 0.18, 4.2) : v.y;
    p.setXYZ(i, v.x, v.y, v.z);
  }
  inselGeo.computeVertexNormals();
}
const insel = new THREE.Mesh(inselGeo, fels);
insel.position.set(0, -1.5, -40);
scene.add(insel);
for (let k = 0; k < 9; k++) { // Felsen im Wasser
  const r = new THREE.Mesh(new THREE.DodecahedronGeometry(1 + rnd() * 2.5, 0), fels);
  const a = rnd() * Math.PI * 2, d = 33 + rnd() * 14;
  r.position.set(Math.cos(a) * d, -0.3, -40 + Math.sin(a) * d);
  r.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3);
  scene.add(r);
}

// ---------- Tempel ----------
const marmor = new THREE.MeshStandardMaterial({ color: 0xf2dcd6, roughness: 0.45, metalness: 0.05 });
const tempel = new THREE.Group();
tempel.position.set(0, 2.6, -40);
scene.add(tempel);
[[16, 0.6, 12], [14.8, 0.6, 10.8], [13.6, 0.6, 9.6]].forEach(([w, h, d], i) => {
  const st = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), marmor);
  st.position.y = i * 0.6;
  tempel.add(st);
});
const saeuleGeo = new THREE.CylinderGeometry(0.45, 0.55, 7, 16, 1);
const kapitellGeo = new THREE.BoxGeometry(1.3, 0.35, 1.3);
const saeulen = [];
for (const z of [-4, -1.33, 1.33, 4]) {
  for (const x of [-6, -3.6, 3.6, 6]) {
    if (Math.abs(x) < 4 && Math.abs(z) < 3) continue; // Mitte frei
    const mat = marmor.clone(); mat.transparent = true;
    const s = new THREE.Mesh(saeuleGeo, mat);
    s.position.set(x, 1.5 + 3.5, z);
    tempel.add(s);
    const k = new THREE.Mesh(kapitellGeo, mat);
    saeulen.push({ mat, x: x + 0, z: z - 40, k });
    k.position.set(x, 1.5 + 7.1, z);
    tempel.add(k);
  }
}
const gebaelk = new THREE.Mesh(new THREE.BoxGeometry(14, 0.9, 10.4), marmor);
gebaelk.position.y = 9.2;
tempel.add(gebaelk);
{ // Giebeldach
  const form = new THREE.Shape();
  form.moveTo(-7.3, 0); form.lineTo(7.3, 0); form.lineTo(0, 2.6); form.lineTo(-7.3, 0);
  const dach = new THREE.Mesh(new THREE.ExtrudeGeometry(form, { depth: 10.6, bevelEnabled: false }), marmor);
  dach.position.set(0, 9.65, -5.3);
  tempel.add(dach);
}

// ---------- Altar, Schale mit Zaubertrank ----------
const altar = new THREE.Mesh(new THREE.BoxGeometry(2.4, 1.6, 1.6), marmor);
altar.position.set(0, 2.6, -0.5);
tempel.add(altar);
const gold = new THREE.MeshStandardMaterial({ color: 0xd9a066, metalness: 0.9, roughness: 0.25 });
const schalenProfil = [];
for (let i = 0; i <= 20; i++) {
  const u = i / 20;
  schalenProfil.push(new THREE.Vector2(0.15 + Math.sin(u * Math.PI * 0.5) * 1.1, u * 0.65));
}
const schale = new THREE.Mesh(new THREE.LatheGeometry(schalenProfil, 40), gold);
schale.material.side = THREE.DoubleSide;
schale.position.set(0, 3.42, -0.5);
tempel.add(schale);
const strudelTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d');
  g.fillStyle = '#5a0010'; g.fillRect(0, 0, 512, 512);
  g.lineCap = 'round';
  for (let arm = 0; arm < 5; arm++) {
    g.beginPath();
    for (let k = 0; k < 200; k++) {
      const u = k / 200, a = arm * 2 * Math.PI / 5 + u * 9, r = u * 250;
      const x = 256 + Math.cos(a) * r, y = 256 + Math.sin(a) * r;
      k ? g.lineTo(x, y) : g.moveTo(x, y);
    }
    g.strokeStyle = arm % 2 ? '#ff5a6a' : '#ffb0a0'; g.lineWidth = 14; g.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
})();
const trank = new THREE.Mesh(new THREE.CircleGeometry(1.15, 48).rotateX(-Math.PI / 2),
  new THREE.MeshStandardMaterial({ color: 0xff3048, map: strudelTex, emissive: 0xffffff, emissiveMap: strudelTex, emissiveIntensity: 0.6, roughness: 0.2 }));
trank.position.set(0, 3.95, -0.5);
tempel.add(trank);
const trankLicht = new THREE.PointLight(0xff3050, 30, 14, 1.6);
trankLicht.position.set(0, 4.6, -0.5);
tempel.add(trankLicht);

// Funken aus dem Trank
const N_FUNKEN = 260;
const funkenGeo = new THREE.BufferGeometry();
const funkenPos = new Float32Array(N_FUNKEN * 3);
const funkenDaten = Array.from({ length: N_FUNKEN }, () => ({ a: rnd() * 6.28, r: rnd() * 1.0, v: 0.6 + rnd() * 1.4, t0: rnd() * 4 }));
funkenGeo.setAttribute('position', new THREE.BufferAttribute(funkenPos, 3));
const punktTex = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 64;
  const g = c.getContext('2d'); const v = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  v.addColorStop(0, 'rgba(255,255,255,1)'); v.addColorStop(0.4, 'rgba(255,190,190,0.6)'); v.addColorStop(1, 'rgba(255,80,80,0)');
  g.fillStyle = v; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c);
})();
const funken = new THREE.Points(funkenGeo, new THREE.PointsMaterial({
  map: punktTex, color: 0xffd0d0, size: 0.07, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false,
}));
funken.position.set(0, 3.95, -0.5);
tempel.add(funken);
function funkenUpdate(s) {
  for (let i = 0; i < N_FUNKEN; i++) {
    const f = funkenDaten[i];
    const tt = ((s + f.t0) * f.v) % 4.5;
    const r = f.r + tt * 0.25;
    funkenPos[i * 3] = Math.cos(f.a + tt * 1.5) * r;
    funkenPos[i * 3 + 1] = tt * 1.1;
    funkenPos[i * 3 + 2] = Math.sin(f.a + tt * 1.5) * r;
  }
  funkenGeo.attributes.position.needsUpdate = true;
}

// ---------- Vase (Amphore) mit gemaltem Muster ----------
function vasenTextur() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512;
  const g = c.getContext('2d');
  g.fillStyle = '#140405'; g.fillRect(0, 0, 1024, 512);
  g.fillStyle = '#c2452e'; g.fillRect(0, 170, 1024, 190);
  // Mäander-Bänder
  g.strokeStyle = '#c2452e'; g.lineWidth = 6;
  for (const y of [120, 400]) {
    for (let x = 0; x < 1024; x += 48) {
      g.beginPath(); g.moveTo(x, y + 24); g.lineTo(x, y); g.lineTo(x + 36, y); g.lineTo(x + 36, y + 18);
      g.lineTo(x + 14, y + 18); g.lineTo(x + 14, y + 8); g.stroke();
    }
  }
  // Figuren im Mittelband: Schiffe und Wellen (schwarz auf rot)
  g.fillStyle = '#140405';
  for (let k = 0; k < 4; k++) {
    const x = 60 + k * 256;
    g.beginPath(); g.moveTo(x, 300); g.lineTo(x + 150, 300); g.lineTo(x + 125, 330); g.lineTo(x + 25, 330); g.fill();
    g.fillRect(x + 72, 200, 6, 100);
    g.beginPath(); g.moveTo(x + 80, 205); g.quadraticCurveTo(x + 140, 245, x + 80, 290); g.fill();
    for (let w = 0; w < 6; w++) {
      g.beginPath(); g.arc(x - 20 + w * 34, 350, 12, Math.PI, 0); g.lineWidth = 5; g.strokeStyle = '#140405'; g.stroke();
    }
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const vasenProfil = [
  [0.0, 0], [0.45, 0], [0.5, 0.1], [0.35, 0.25], [0.55, 0.5], [0.95, 1.1], [1.05, 1.6], [0.95, 2.1],
  [0.6, 2.6], [0.32, 2.85], [0.3, 3.25], [0.5, 3.4], [0.46, 3.5],
].map(([r, y]) => new THREE.Vector2(r, y));
const vase = new THREE.Mesh(new THREE.LatheGeometry(vasenProfil, 64),
  new THREE.MeshStandardMaterial({ map: vasenTextur(), roughness: 0.35, metalness: 0.1 }));
const sockel = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.0, 1.4, 32), marmor);
const vasenGruppe = new THREE.Group();
vasenGruppe.add(sockel); sockel.position.y = 0.7;
vasenGruppe.add(vase); vase.position.y = 1.4;
for (const s of [-1, 1]) { // Henkel
  const h = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.07, 10, 24, Math.PI), vase.material);
  h.position.set(s * 0.62, 1.4 + 2.75, 0); h.rotation.z = s > 0 ? -Math.PI / 2 : Math.PI / 2;
  vasenGruppe.add(h);
}
vasenGruppe.position.set(2.4, 1.5, 2.0);
vasenGruppe.scale.setScalar(0.6);
tempel.add(vasenGruppe);
const vasenLicht = new THREE.SpotLight(0xffd0c0, 60, 20, 0.5, 0.6, 1.5);
vasenLicht.position.set(6, 9, 6);
vasenLicht.target = vase;
tempel.add(vasenLicht);

// ---------- fallende Blütenblätter ----------
const N_BL = 140;
const blattGeo = new THREE.PlaneGeometry(0.22, 0.32);
const blaetter = new THREE.InstancedMesh(blattGeo, new THREE.MeshStandardMaterial({
  color: 0xd81c3a, side: THREE.DoubleSide, roughness: 0.6, emissive: 0x400008,
}), N_BL);
const blattDaten = Array.from({ length: N_BL }, () => ({
  x: (rnd() - 0.5) * 30, z: -40 + (rnd() - 0.5) * 30, y0: rnd() * 20, v: 0.6 + rnd() * 0.8,
  dreh: new THREE.Vector3(rnd(), rnd(), rnd()), ph: rnd() * 6.28,
}));
scene.add(blaetter);
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler();
function blaetterUpdate(s) {
  blattDaten.forEach((b, i) => {
    const y = 18 - ((b.y0 + s * b.v) % 18);
    _e.set(b.dreh.x * s * 2 + b.ph, b.dreh.y * s * 2, b.dreh.z * s);
    _q.setFromEuler(_e);
    _m.compose(new THREE.Vector3(b.x + Math.sin(s + b.ph) * 1.2, y, b.z), _q, new THREE.Vector3(1, 1, 1));
    blaetter.setMatrixAt(i, _m);
  });
  blaetter.instanceMatrix.needsUpdate = true;
}

// ---------- Kamerafahrt (Keyframes: Zeit, Position, Blickziel) ----------
const KEYS = [
  [0.0, [0, 5, 70], [0, 5, -40]],
  [3.7, [1.5, 4.6, 8], [0, 7, -40]],
  [6.0, [0, 6.2, -28], [0, 6.5, -40]],
  [8.0, [0.6, 9.4, -35.6], [0, 6.4, -40.5]],
  [10.0, [-2.6, 8.8, -37.0], [0, 6.4, -40.5]],
  [11.6, [-0.6, 7.2, -34.6], [2.4, 6.3, -38]],
  [12.5, [3.0, 7.0, -33.6], [2.4, 6.3, -38]],
  [13.6, [5.6, 6.8, -37.0], [2.4, 6.2, -38]],
  [15.2, [4, 12.5, -29], [0, 6, -40]],
  [17.4, [0, 28, -14], [0, 3, -40]],
];
const v3 = a => new THREE.Vector3(...a);
const KAM = new THREE.CatmullRomCurve3(KEYS.map(k => v3(k[1])), false, 'catmullrom', 0.5);
const ZIEL = new THREE.CatmullRomCurve3(KEYS.map(k => v3(k[2])), false, 'catmullrom', 0.5);
function kurvenWert(kurve, s) {
  let k = 0;
  while (k < KEYS.length - 2 && s > KEYS[k + 1][0]) k++;
  const u = Math.min(Math.max((s - KEYS[k][0]) / (KEYS[k + 1][0] - KEYS[k][0]), 0), 1);
  return kurve.getPoint((k + u) / (KEYS.length - 1));
}

window.renderAt = function (s) {
  wellen(s);
  funkenUpdate(s);
  blaetterUpdate(s);
  const p = puls(s);
  trankLicht.intensity = 16 + 30 * p;
  trank.material.emissiveIntensity = 0.55 + 0.6 * p;
  trank.rotation.y = s * 0.8;
  vase.rotation.y = s * 0.35;
  const kp = kurvenWert(KAM, s);
  camera.position.copy(kp);
  camera.position.y += Math.sin(s * 0.9) * 0.15; // leichtes Schweben
  camera.lookAt(kurvenWert(ZIEL, s));
  // Säulen dicht vor der Kamera weich ausblenden
  for (const c of saeulen) {
    const d = Math.hypot(camera.position.x - c.x, camera.position.z - c.z);
    const o = Math.min(Math.max((d - 1.8) / 1.5, 0), 1);
    c.mat.opacity = o * o * (3 - 2 * o);
    c.mat.depthWrite = c.mat.opacity > 0.98;
  }
  camera.fov = 50 - 4 * p;            // kleiner "Zoom-Schlag" auf dem Beat
  camera.updateProjectionMatrix();
  renderer.render(scene, camera);
  return true;
};
window.bereit = true;
