// なちゃっと氏の新しい魚(2026-12-13 ムーちゃんが取得、CC0 1.0)から選んだ種で fish3.glb を作る
// 作りは fish2.glb と同じ: 帯の魚は 遠く用=_lo、近く用=元の形(_hi)、テクスチャ512x320 WebP共有、_FIN/_PIVは外してmeshopt圧縮
// まぎれこみ(role: plush)は1匹だけなので、元の細かい形を1つだけ入れる
// 使い方: node build3.mjs <元のGLBのフォルダ> <prep3.pyの出力フォルダ(tex_*.webp と meta_all.json)> <出力.glb>
import { NodeIO, Document } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import fs from 'node:fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const [, , K, T, OUT] = process.argv;
const meta = JSON.parse(fs.readFileSync(T + '/meta_all.json', 'utf8'));
// 帯に入れる種(33種)。色が足りない所(紫・黄緑〜緑・青)を埋める種と、川の魚・テトラを選んだ
const BAND = ['demekin', 'kinki', 'betta', 'nenbutsu', 'nijimasu', 'ramynose', 'glowlight', 'oikawa_male',
  'baratanago', 'akahire', 'apisto', 'yamame', 'amago', 'iwana', 'kawamutsu', 'ayu', 'oikawa_female', 'yaritanago', 'motsugo',
  'hakofugu', 'tsunodashi', 'mongara', 'blackbass', 'oikawa_male2', 'congotetra', 'sayori', 'sanma', 'tobiuo', 'wakasagi',
  'konoshiro', 'penguintetra', 'ginbuna', 'angelfish'];
// まぎれこみ(1匹ずつ、近い色の所にまぎれる)
const PLUSH = ['taiyaki', 'plush_turq', 'rakugaki', 'chibidai'];
// 色相を手で置く種。測った値が模様の2色の間になる種・銀色の種(fish2と同じく銀は青の側=イワシの群れのあたり)・色の足りない所へ寄せる種
const HUE_FIX = { baratanago: 300, blackbass: 80, oikawa_male2: 150, congotetra: 185, hakofugu: 52,
  sayori: 195, wakasagi: 198, ginbuna: 200, konoshiro: 202, sanma: 205, penguintetra: 207, tobiuo: 215, angelfish: 235 };
const COUNT = { hakofugu: 3, tsunodashi: 3, mongara: 3, angelfish: 3 };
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
for (const id of [...BAND, ...PLUSH]) {
  const plush = PLUSH.includes(id);
  const hi = await io.read(K + '/' + id + '.glb'), lo = await io.read(K + '/' + id + '_lo.glb');
  const srcNode = hi.getRoot().listNodes().find(n => n.getMesh());
  const sw = srcNode.getExtras().swim;
  const hue = HUE_FIX[id] ?? meta[id].hue;
  const ex = plush ? { swim: sw, base: id, hue: null, hp: null, count: 0 }
    : { swim: sw, base: id, hue, hp: Math.round(((hue + 20) % 360) * 10) / 10, count: COUNT[id] ?? 4 };
  const srcMat = hi.getRoot().listMaterials()[0];
  const tex = doc.createTexture(id).setImage(fs.readFileSync(T + '/tex_' + id + '.webp')).setMimeType('image/webp');
  const mat = doc.createMaterial(id).setAlphaMode('BLEND').setDoubleSided(true).setMetallicFactor(0).setRoughnessFactor(srcMat.getRoughnessFactor()).setBaseColorTexture(tex);
  const forms = plush ? [[hi, 'plush', id]] : [[lo, 'band', id], [hi, 'hi', id + '_hi']];
  for (const [d, role, name] of forms) {
    const sp = d.getRoot().listMeshes()[0].listPrimitives()[0];
    const mesh = doc.createMesh(name).addPrimitive(copyPrim(sp, mat));
    scene.addChild(doc.createNode(name).setMesh(mesh).setExtras({ ...ex, role }));
  }
  console.log(id, ex.hue, ex.hp, ex.count, sw.name);
}
await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
await io.write(OUT, doc);
console.log('bytes', fs.statSync(OUT).size);
