// なちゃっと氏の新しい魚(2026-12-13 ムーちゃんが取得、CC0 1.0)のうち、fish3.glb に入れなかった種で fish4.glb を作る(2026-12-13)
//  - 帯に少しずつ混ぜる茶色・灰色の47種: 遠く用=_lo(role: band)。体長30cm以上の種だけ近く用=元の形(role: hi)も入れる
//    (各1〜3匹なので、小さい魚は_loだけで足りる。全部に元の形を入れると約4.7MB、この形で約3.9MB)
//  - 潜ったときの砂地の脇役12種(チンアナゴ・ヒラメ・エイ・タツノオトシゴ・ウナギなど): 近くで見るので元の形だけ(role: side)
// テクスチャは512x320 WebP(prep3.py で作ったもの)、_FIN/_PIVは外してmeshopt圧縮
// 使い方: node build4.mjs <元のGLBのフォルダ> <prep3.pyの出力フォルダ(tex_*.webp と meta_all.json)> <出力.glb>
import { NodeIO, Document } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import fs from 'node:fs';
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const [, , K, T, OUT] = process.argv;
const meta = JSON.parse(fs.readFileSync(T + '/meta_all.json', 'utf8'));
// 帯に混ぜる47種(茶色・灰色が多く、色の帯の中では目立ちにくいので、各1〜3匹だけ)
// グラスキャットは入れない: 体が透けて見える魚で、画像の体のほとんどが半透明。この作品の描き方(半分より薄い所は描かない)だと体が欠ける
const BAND = ['aigo', 'ainame', 'blackmolly', 'bluegill', 'bora', 'bristlenose', 'donko', 'gar', 'garra', 'gonzui',
  'hatahata', 'hatchet', 'herabuna', 'hokke', 'ikanago', 'ishidai', 'ishigakidai', 'itou', 'kamatsuka', 'kamuruchi', 'kanpachi',
  'kawahagi', 'kobudai', 'kue', 'kuromutsu', 'kusafugu', 'madara', 'mahata', 'mahaze', 'matoudai', 'namazu', 'otocinclus',
  'pandacory', 'polypterus', 'shimadojou', 'shirogisu', 'shiroguchi', 'shirozake', 'shishamo', 'silverarowana', 'sterbai',
  'suketoudara', 'suzumedai', 'torafugu', 'tsubameuo', 'umazurahagi', 'yoshinobori'];
// 色の薄い種(銀色・黒・白黒)は、測った色相ではなく帯のあちこちに置く(体の薄い色の所は、その場所の帯の色に少し染まる)
//  銀色は今までと同じく緑〜青の側、黒っぽい種・模様の種は緑と青〜紫の側へ
const HUE_FIX = { herabuna: 160, ikanago: 165, shishamo: 170, itou: 175, shirozake: 180, kanpachi: 190, bora: 195, silverarowana: 200,
  suketoudara: 210, shiroguchi: 220, umazurahagi: 95, torafugu: 110, ishigakidai: 130, ishidai: 250, kuromutsu: 270,
  blackmolly: 285, tsubameuo: 300, matoudai: 320 };
// 脇役(潜ったときの砂地)
const SIDE = ['chinanago', 'nishikianago', 'gamingchinanago', 'hirame', 'makogarei', 'akaei', 'tatsunootoshigo',
  'unagi', 'maanago', 'utsubo', 'harisenbon', 'discus_pigeon'];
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
for (const id of [...BAND, ...SIDE]) {
  const side = SIDE.includes(id);
  const hi = await io.read(K + '/' + id + '.glb'), lo = side ? null : await io.read(K + '/' + id + '_lo.glb');
  const srcNode = hi.getRoot().listNodes().find(n => n.getMesh());
  const sw = srcNode.getExtras().swim;
  const len = sw.length;
  const hue = HUE_FIX[id] ?? meta[id].hue;
  // 匹数: 小さい魚(10cmまで)3匹、50cm以上の大きい魚1匹、ほか2匹
  const ex = side ? { swim: sw, base: id, hue: meta[id].hue, hp: null, count: 0 }
    : { swim: sw, base: id, hue, hp: Math.round(((hue + 20) % 360) * 10) / 10, count: len <= 0.1 ? 3 : len >= 0.5 ? 1 : 2 };
  const srcMat = hi.getRoot().listMaterials()[0];
  const tex = doc.createTexture(id).setImage(fs.readFileSync(T + '/tex_' + id + '.webp')).setMimeType('image/webp');
  const mat = doc.createMaterial(id).setAlphaMode('BLEND').setDoubleSided(true).setMetallicFactor(0).setRoughnessFactor(srcMat.getRoughnessFactor()).setBaseColorTexture(tex);
  const forms = side ? [[hi, 'side', id]] : len >= 0.3 ? [[lo, 'band', id], [hi, 'hi', id + '_hi']] : [[lo, 'band', id]];
  for (const [d, role, name] of forms) {
    const sp = d.getRoot().listMeshes()[0].listPrimitives()[0];
    const mesh = doc.createMesh(name).addPrimitive(copyPrim(sp, mat));
    scene.addChild(doc.createNode(name).setMesh(mesh).setExtras({ ...ex, role }));
  }
  console.log(id, side ? 'side' : 'band', ex.hue, ex.hp, ex.count, sw.name);
}
await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
await io.write(OUT, doc);
console.log('bytes', fs.statSync(OUT).size);
