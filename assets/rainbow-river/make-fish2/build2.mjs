// 魚キットの新しい14種で fish2.glb を作る(遠く用=_lo、近く用=元の形、テクスチャ512x320 WebP共有、_FIN/_PIVは外してmeshopt圧縮)
import { NodeIO, Document } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import fs from 'node:fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const K = '/home/claude/art-playground/assets/fish-kit/fish/';
const meta = JSON.parse(fs.readFileSync('meta.json', 'utf8'));
// 色相: 灰色・銀の魚(彩度の高い画素でも色がまとまらない)は、銀の群れのいる青の側に手で置く
const HUE_FIX = { suzuki: 200, tachiuo: 205, kuchibuto: 215 };
const COUNT = { madai: 6, shibudai: 5, tachiuo: 2 };
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const doc = new Document();
doc.createExtension(EXTTextureWebP).setRequired(true);
const buf = doc.createBuffer();
const scene = doc.createScene();
function copyPrim(srcPrim, mat) {
  const p = doc.createPrimitive().setMaterial(mat);
  for (const sem of ['POSITION', 'NORMAL', 'TEXCOORD_0']) {
    const a = srcPrim.getAttribute(sem);
    p.setAttribute(sem, doc.createAccessor().setType(a.getType()).setArray(a.getArray().slice()).setBuffer(buf));
  }
  const ix = srcPrim.getIndices();
  p.setIndices(doc.createAccessor().setType('SCALAR').setArray(ix.getArray().slice()).setBuffer(buf));
  return p;
}
for (const id of Object.keys(meta)) {
  const hi = await io.read(K + id + '.glb'), lo = await io.read(K + id + '_lo.glb');
  const srcNode = hi.getRoot().listNodes().find(n => n.getMesh());
  const sw = srcNode.getExtras().swim;
  const hue = HUE_FIX[id] ?? meta[id].hue;
  const ex = { swim: sw, base: id, hue, hp: Math.round(((hue + 20) % 360) * 10) / 10, count: COUNT[id] ?? 4 };
  const srcMat = hi.getRoot().listMaterials()[0];
  const tex = doc.createTexture(id).setImage(fs.readFileSync('tex_' + id + '.webp')).setMimeType('image/webp');
  const mat = doc.createMaterial(id).setAlphaMode('BLEND').setDoubleSided(true).setMetallicFactor(0).setRoughnessFactor(srcMat.getRoughnessFactor()).setBaseColorTexture(tex);
  for (const [d, role, name] of [[lo, 'band', id], [hi, 'hi', id + '_hi']]) {
    const sp = d.getRoot().listMeshes()[0].listPrimitives()[0];
    const mesh = doc.createMesh(name).addPrimitive(copyPrim(sp, mat));
    scene.addChild(doc.createNode(name).setMesh(mesh).setExtras({ ...ex, role }));
  }
  console.log(id, ex.hue, ex.hp, ex.count, sw.name);
}
await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
await io.write('fish2_raw.glb', doc);
console.log('bytes', fs.statSync('fish2_raw.glb').size);
