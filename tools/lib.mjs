// Shared: load site/rover.json as a list of parts in the CAD frame (mm, Z up).
import { NodeIO } from '@gltf-transform/core';
import { KHRMeshQuantization } from '@gltf-transform/extensions';
import fs from 'fs';
export const SITE = new URL('../site/', import.meta.url).pathname;
export const MODEL = SITE + 'rover.json';
export const io = new NodeIO().registerExtensions([KHRMeshQuantization]);

export async function readModel(file = MODEL) {
  const raw = JSON.parse(fs.readFileSync(file, 'utf8'));
  const bin = new Uint8Array(Buffer.from(raw.buffers[0].uri.split(',')[1], 'base64'));
  raw.buffers[0].uri = 'rover.bin';
  return io.readJSON({ json: raw, resources: { 'rover.bin': bin } });
}
export async function writeModel(doc, file = MODEL) {
  const { json, resources } = await io.writeJSON(doc);
  json.buffers[0].uri = 'data:application/octet-stream;base64,' + Buffer.from(Object.values(resources)[0]).toString('base64');
  fs.writeFileSync(file, JSON.stringify(json));
}
// glTF world (m, Y up) -> CAD (mm, Z up)
export const toCad = ([x, y, z]) => [x * 1000, -z * 1000, y * 1000];
export const toWorld = ([x, y, z]) => [x / 1000, z / 1000, -y / 1000];
export function xf(m, [x, y, z]) {
  return [m[0]*x+m[4]*y+m[8]*z+m[12], m[1]*x+m[5]*y+m[9]*z+m[13], m[2]*x+m[6]*y+m[10]*z+m[14]];
}
export function cadGeometry(node) {
  const m = node.getWorldMatrix(), pos = [], idx = [];
  for (const p of node.getMesh().listPrimitives()) {
    const a = p.getAttribute('POSITION'), base = pos.length / 3, v = [0, 0, 0];
    for (let i = 0; i < a.getCount(); i++) { a.getElement(i, v); pos.push(...toCad(xf(m, v))); }
    const ix = p.getIndices(); const n = ix ? ix.getCount() : a.getCount();
    for (let i = 0; i < n; i++) idx.push(base + (ix ? ix.getScalar(i) : i));
  }
  const min = [1e9,1e9,1e9], max = [-1e9,-1e9,-1e9];
  for (let i = 0; i < pos.length; i++) { const k = i % 3; if (pos[i] < min[k]) min[k] = pos[i]; if (pos[i] > max[k]) max[k] = pos[i]; }
  return { pos, idx, min, max };
}
export function listParts(doc) {
  return doc.getRoot().listNodes().filter(n => n.getMesh()).map((node, i) => {
    const e = node.getExtras() || {};
    return { i, node, label: e.label || node.getName(), kind: e.kind, group: e.group, ...cadGeometry(node) };
  });
}
