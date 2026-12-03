// fish.glb の各メッシュの頂点位置を、ノードの変換を焼き戻した「メートル」の値で書き出す
// 使い方: node dump.mjs <fish.glb> <out.json> <out.bin>
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import fs from 'node:fs';

const [, , inFile, outJson, outBin] = process.argv;
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const doc = await io.read(inFile);
const list = [];
const chunks = [];
let off = 0;
for (const node of doc.getRoot().listNodes()) {
  const mesh = node.getMesh();
  if (!mesh) continue;
  const m = node.getWorldMatrix();
  const prims = mesh.listPrimitives();
  if (prims.length !== 1) throw new Error('prims ' + node.getName());
  const pos = prims[0].getAttribute('POSITION');
  const n = pos.getCount();
  const out = new Float32Array(n * 3);
  const e = [0, 0, 0];
  for (let i = 0; i < n; i++) {
    pos.getElement(i, e);
    out[i * 3] = m[0] * e[0] + m[4] * e[1] + m[8] * e[2] + m[12];
    out[i * 3 + 1] = m[1] * e[0] + m[5] * e[1] + m[9] * e[2] + m[13];
    out[i * 3 + 2] = m[2] * e[0] + m[6] * e[1] + m[10] * e[2] + m[14];
  }
  const ex = node.getExtras() || {};
  const mex = mesh.getExtras() || {};
  list.push({ node: node.getName(), mesh: mesh.getName(), role: ex.role || mex.role, base: ex.base || mex.base, count: n, off });
  chunks.push(Buffer.from(out.buffer));
  off += n * 12;
}
fs.writeFileSync(outJson, JSON.stringify(list, null, 1));
fs.writeFileSync(outBin, Buffer.concat(chunks));
console.log('meshes', list.length, 'verts', off / 12);
