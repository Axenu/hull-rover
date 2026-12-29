// Brings site/rover.json (exported from RV-00) in line with the design where the
// CAD assembly lags behind or leaves small hardware out. Safe to run repeatedly:
// every fix first looks at the geometry and skips what is already right.
//   npm run model
import * as THREE from 'three';
import { prune, quantize, dequantize } from '@gltf-transform/functions';
import { readModel, writeModel, listParts } from './lib.mjs';

const doc = await readModel();
await doc.transform(dequantize());
const root = doc.getRoot(), buf = root.listBuffers()[0];
const rover = root.listNodes().find(n => n.getName() === '_rover');   // its frame is CAD mm, Z up
const log = [];
const mid = (p, k) => (p.min[k] + p.max[k]) / 2;
let parts = listParts(doc);
const find = (re, group) => parts.filter(p => re.test(p.label) && (!group || p.group === group));

/* ---- helpers: geometry in the CAD frame, added straight under the rover node ---- */
function addPart(label, kind, group, geos, mat) {
  const P = [], N = [], I = [];
  for (const g0 of geos) {
    const g = g0.index ? g0 : g0.clone(); if (!g.attributes.normal) g.computeVertexNormals();
    const base = P.length / 3, n = g.attributes.position.count;
    P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array);
    if (g.index) for (const i of g.index.array) I.push(i + base); else for (let i = 0; i < n; i++) I.push(i + base);
  }
  const acc = (type, arr) => doc.createAccessor().setType(type).setArray(arr).setBuffer(buf);
  const prim = doc.createPrimitive().setAttribute('POSITION', acc('VEC3', new Float32Array(P)))
    .setAttribute('NORMAL', acc('VEC3', new Float32Array(N))).setIndices(acc('SCALAR', new Uint32Array(I))).setMaterial(mat);
  rover.addChild(doc.createNode(label).setMesh(doc.createMesh(label).addPrimitive(prim)).setExtras({ label, kind, group }));
}
function geoOf(p) {           // part -> THREE geometry in the CAD frame
  const g = new THREE.BufferGeometry();
  const wm = new THREE.Matrix4().fromArray(p.node.getWorldMatrix());
  const cad = new THREE.Matrix4().set(1000,0,0,0, 0,0,-1000,0, 0,1000,0,0, 0,0,0,1);
  const P = [], N = [], I = [];
  for (const pr of p.node.getMesh().listPrimitives()) {
    const base = P.length / 3; P.push(...pr.getAttribute('POSITION').getArray()); N.push(...pr.getAttribute('NORMAL').getArray());
    const ix = pr.getIndices(); if (ix) for (const i of ix.getArray()) I.push(i + base);
    else for (let i = base; i < P.length / 3; i++) I.push(i);
  }
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N), 3));
  g.setIndex(I); g.applyMatrix4(cad.multiply(wm)); g.normalizeNormals();
  return g;
}
const matOf = p => p.node.getMesh().listPrimitives()[0].getMaterial();
function replace(p, geos, label = p.label) { addPart(label, p.kind, p.group, geos, matOf(p)); p.node.dispose(); }
const UP = new THREE.Vector3(0, 1, 0);
function cyl(r, a, b, seg = 32) {       // cylinder from point a to point b
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A);
  const g = new THREE.CylinderGeometry(r, r, d.length(), seg);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()));
  const c = A.add(B).multiplyScalar(.5); return g.translate(c.x, c.y, c.z);
}
function ring(R, r, c, axis) {
  const g = new THREE.TorusGeometry(R, r, 12, 56);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...axis)));
  return g.translate(...c);
}

/* ---- 1. labels: hardware the exporter named after its neighbour, and "#1 / R x-31" suffixes ---- */
for (const p of find(/^BR-01 Disc brush/)) {
  const dx = p.max[0] - p.min[0]; if (dx > 60) continue;
  p.label = dx > 15 ? (mid(p, 2) < 40 ? 'Brush cap bearing 608 front' : 'Brush cap bearing 608 rear') : 'Carriage screw M4×10';
}
for (const p of parts) {
  let l = p.label.replace(/ #\d+$/, '').replace(/ [RL] x-?\d+( z-?\d+)?$/, '').replace(/ lower\b/, '').replace(/ \(left\)$/, '');
  l = l.charAt(0).toUpperCase() + l.slice(1);
  if (p.group === 'Left track module') l = l.replace(/^(TM-0[57]) /, '$1L ');      // mirrored plates have their own files
  const e = p.node.getExtras();
  if (e.label !== l) { p.node.setExtras({ ...e, label: l }).setName(l); log.push(`label: ${e.label} -> ${l}`); }
  p.label = l;
}

/* ---- 2. TM-14 v3.1 (D059): seal + front 608 pocket starts at the flange face, 5.5 mm deeper ---- */
for (const p of [...find(/^Shaft seal/), ...find(/^Drive cap bearing 608 front/), ...find(/^Brush cap bearing 608 front/)]) {
  const brush = p.group === 'Brush units', seal = /seal/.test(p.label);
  const want = brush ? (seal ? 24.5 : 31.5) : (seal ? 156.5 : 149.5), is = brush ? mid(p, 2) : Math.abs(mid(p, 1));
  if (Math.abs(want - is) < 0.2) continue;
  const g = geoOf(p); brush ? g.translate(0, 0, want - is) : g.translate(0, Math.sign(mid(p, 1)) * (want - is), 0);
  replace(p, [g]); log.push(`moved ${p.group}: ${p.label} by ${(want - is).toFixed(1)}`);
}

/* ---- 3. brush stub shaft: same 13 mm behind the cap as the drive (Z 65.5), or it hits the motor shaft ---- */
for (const p of find(/^Brush stub shaft/)) {
  if (p.max[2] < 65.6) continue;
  const g = geoOf(p), a = g.attributes.position; for (let i = 0; i < a.count; i++) if (a.getZ(i) > 65.5) a.setZ(i, 65.5);
  replace(p, [g]); log.push('brush stub shaft trimmed to 65.5');
}

/* ---- 3b. brush pod tube: 135.5 like the drive pods (D060). At 125 the motor can hits the ribs inside TM-10 ---- */
for (const p of find(/^Brush pod tube/)) {
  if (p.max[2] > 160) continue;
  const g = geoOf(p), a = g.attributes.position; for (let i = 0; i < a.count; i++) if (a.getZ(i) > 100) a.setZ(i, a.getZ(i) + 10.5);
  replace(p, [g]); log.push('brush pod tube lengthened to 135.5');
}

/* ---- 4. gearmotor: draw its boss and output shaft (motor.md) ---- */
for (const p of find(/gearmotor/, 'Right track module').concat(find(/gearmotor/, 'Left track module'))) {
  const s = Math.sign(mid(p, 1)), top = Math.max(Math.abs(p.min[1]), Math.abs(p.max[1])); if (top > 100) continue;
  replace(p, [geoOf(p), cyl(6, [0, s * 92.5, 0], [0, s * 98.5, 0]), cyl(3, [0, s * 98.5, 0], [0, s * 114, 0])]); log.push('motor shaft added');
}

/* ---- 5. O-rings and tube screws (D053), never modelled ---- */
parts = listParts(doc);
const steel = matOf(find(/^Cap screw/)[0]), black = matOf(find(/^Cable gland/)[0]);
const tapper = (base, dir) => { const at = d => base.map((v, k) => v + dir[k] * d); return [cyl(1.4, at(-8), at(0), 16), cyl(2.7, at(0), at(2), 24)]; };
for (const [group, s] of [['Right track module', 1], ['Left track module', -1]]) {
  if (!find(/^O-ring/, group).length) {
    for (const y of [134.5, 144.5, 27.5]) addPart('O-ring 40×3', 'bought', group, [ring(21.8, 1.5, [7, s * y, 0], [0, 1, 0])], black);
    log.push(group + ': O-rings');
  }
  if (!find(/^Tube screw/, group).length) {
    for (const y of [150.5, 22]) for (const z of [1, -1]) addPart('Tube screw M3×8 self-tapping', 'bought', group, tapper([7, s * y, z * 25], [0, 0, z]), steel);
    log.push(group + ': tube screws');
  }
}

/* ---- 6. brush pods: same inside as the drive pod (D031, D051). Drive frame -> brush frame ---- */
parts = listParts(doc);
if (!find(/gearmotor/, 'Brush units').length) {
  const R = 'Right track module';
  for (const cy of [87, -87]) {
    const toBrush = new THREE.Matrix4().set(1,0,0,156, 0,0,1,cy, 0,-1,0,181, 0,0,0,1);
    const copy = (re, label) => { for (const p of find(re, R)) addPart(label || p.label, p.kind, 'Brush units', [geoOf(p).applyMatrix4(toBrush)], matOf(p)); };
    copy(/gearmotor/, 'JGB37-520 gearmotor, 24 V, ~200 rpm');
    copy(/^(Shaft coupler|TM-16|M3×8 socket|M3×8 countersunk|M3 heat-set|O-ring|Tube screw|TM-10|Cable gland)/);
  }
  log.push('brush pods: motor, plate, coupler, rear cap, O-rings, screws');
}

if (!log.length) { console.log('Model already up to date.'); process.exit(0); }
await doc.transform(prune(), quantize({ quantizePosition: 16, quantizeNormal: 8 }));
await writeModel(doc);
console.log(log.join('\n')); console.log('parts:', listParts(doc).length);
