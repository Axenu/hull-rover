// Checks site/build-steps.json against site/rover.json:
//  1. every part of the rover is added in exactly one step, every selector finds something
//  2. nothing already in place blocks a part on its way in
//  3. the key or wrench can reach every screw
//   npm run check        (exit code 1 if anything is wrong; also runs before each deploy)
import fs from 'fs';
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { SITE, readModel, listParts } from './lib.mjs';
import { expand, centre } from '../site/build-core.js';

const TOL = 0.6;     // mm of overlap that counts as contact: threads, press fits, rounding
const parts = listParts(await readModel());
const data = JSON.parse(fs.readFileSync(SITE + 'build-steps.json', 'utf8'));
const { steps, chapters, errors } = expand(data, parts);
const problems = errors.map(e => 'DATA   ' + e);

const V = a => new THREE.Vector3(...a);
const bvh = p => p.bvh ??= (() => { const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p.pos), 3)); g.setIndex(p.idx.slice()); return new MeshBVH(g); })();
// all points where a ray is deeper than TOL inside a part, up to distance len
function blocked(p, o, d, len) {
  const hits = bvh(p).raycast(new THREE.Ray(o, d), THREE.DoubleSide).map(h => h.distance).filter(t => t < len).sort((a, b) => a - b);
  const cuts = [0, ...hits, len], q = new THREE.Vector3();
  for (let i = 0; i + 1 < cuts.length; i++) {
    if (cuts[i + 1] - cuts[i] < 0.3) continue;
    q.copy(o).addScaledVector(d, (cuts[i] + cuts[i + 1]) / 2);
    const near = bvh(p).closestPointToPoint(q); if (near.distance < TOL) continue;
    // inside? majority vote of parity in 3 directions
    let odd = 0; for (const r of [[.31, .87, .38], [-.77, .21, .6], [.12, -.5, -.86]]) {
      const ds = bvh(p).raycast(new THREE.Ray(q, V(r).normalize()), THREE.DoubleSide).map(h => h.distance).sort((a, b) => a - b);
      odd += ds.filter((t, k) => !k || t - ds[k - 1] > 1e-4).length % 2;
    }
    if (odd >= 2) return near.distance;
  }
  return 0;
}
const swept = (p, v) => [0, 1, 2].map(k => [p.min[k] + Math.min(0, v[k]), p.max[k] + Math.max(0, v[k])]);
const meets = (box, q) => box.every(([a, b], k) => a < q.max[k] - .01 && b > q.min[k] + .01);
// points on a part: n corners + n points spread over the faces by area (corners alone miss two equal rings)
const corners = (p, n) => { const c = p.pos.length / 3, st = Math.max(1, Math.floor(c / n)), out = []; for (let i = 0; i < c; i += st) out.push(V([p.pos[i*3], p.pos[i*3+1], p.pos[i*3+2]])); return out; };
function faces(p, n) {
  const at3 = k => V(p.pos.slice(p.idx[k] * 3, p.idx[k] * 3 + 3)), out = []; let total = 0; const cum = [];
  for (let t = 0; t < p.idx.length; t += 3) { const a = at3(t); total += at3(t + 1).sub(a).cross(at3(t + 2).sub(a)).length(); cum.push(total); }
  let t = 0, seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < n; k++) { const want = (k + .5) / n * total; while (cum[t] < want) t++;
    let u = rnd(), v = rnd(); if (u + v > 1) { u = 1 - u; v = 1 - v; } const a = at3(t * 3);
    out.push(a.clone().addScaledVector(at3(t * 3 + 1).sub(a), u).addScaledVector(at3(t * 3 + 2).sub(a), v)); }
  return out;
}
const sample = (p, n) => (p.pts ??= [...corners(p, n), ...faces(p, n)]);
const at = p => p.label + ' @' + centre(p).map(v => v.toFixed(0)).join(',');

const known = []; let paths = 0, reach = 0;
for (const s of steps) {
  const present = new Set(s.before);
  for (const lvl of [...new Set(s.groups.map(g => g.at))].sort((a, b) => a - b)) {
    const now = s.groups.filter(g => g.at === lvl);
    for (const g of now) {
      const own = new Set(g.items.map(x => x.i)), seen = new Set();
      for (const { i, from } of g.items) {
        const p = parts[i], len = Math.hypot(...from); if (!len || g.flex) continue;
        const d = V(from).normalize(), back = d.clone().negate(), box = swept(p, from); paths++;
        for (const j of present) {
          if (own.has(j)) continue; const q = parts[j]; if (!meets(box, q) || g.ignore.some(x => q.label.startsWith(x))) continue;
          let deep = 0; for (const o of sample(p, 400)) deep = Math.max(deep, blocked(q, o, d, len));
          if (!deep) for (const o of sample(q, 400)) deep = Math.max(deep, blocked(p, o, back, len));
          const key = p.label + q.label; if (deep && !seen.has(key)) { seen.add(key); const ok = s.known.find(k => p.label.startsWith(k[0]) && q.label.startsWith(k[1])); if (ok) known.push(`KNOWN  ${s.id}: ${ok[2]}`); else problems.push(`PATH   ${s.id} "${s.title}": ${at(p)} runs ${deep.toFixed(1)} mm into ${at(q)}`); }
        }
      }
    }
    for (const g of now) for (const x of g.items) present.add(x.i);
    for (const g of now) if (g.tool) for (const { i, from } of g.items) {
      const p = parts[i], d = V(from).normalize(), c = V(centre(p)); reach++;
      const top = Math.max(...corners(p, 4000).map(v => v.clone().sub(c).dot(d)));
      const u = new THREE.Vector3().crossVectors(d, Math.abs(d.z) < .9 ? V([0, 0, 1]) : V([1, 0, 0])).normalize(), w = new THREE.Vector3().crossVectors(d, u);
      for (const j of present) {
        if (j === i) continue; const q = parts[j]; let hit = 0;
        for (let k = 0; k < 12 && !hit; k++) { const a = k * Math.PI / 6;
          hit = blocked(q, c.clone().addScaledVector(d, top + .5).addScaledVector(u, Math.cos(a) * g.tool.r).addScaledVector(w, Math.sin(a) * g.tool.r), d, g.tool.len); }
        if (hit) problems.push(`REACH  ${s.id} "${s.title}": the key to ${at(p)} is blocked by ${at(q)}`);
      }
    }
  }
}
console.log(`${steps.length} steps in ${chapters.length} chapters, ${parts.length} parts, ${paths} insertion paths, ${reach} screws checked for key access`);
if (known.length) console.log(known.join('\n'));
if (problems.length) { console.log(problems.join('\n')); console.log(`\n${problems.length} problem(s)`); process.exit(1); }
console.log('OK');
