# fish.glb の各形の頂点ごとに、元データ(なちゃっと水族館の GLB)のヒレの印を写して fins.bin を作る
# 使い方: python3 build_fins.py <meshes.json> <meshes.bin> <元データのフォルダ(複数可、:区切り)> <出力 fins.bin>
# fins.bin = [u32 JSONの長さ][JSON][0埋めで4の倍数][各形の頂点ごとに u8 種類, u8 重み]
#   種類: 0=体 1=ひれ(はためく) 2=胸びれ(+Z側) 3=胸びれ(-Z側)
#   重み: ひれ=体からの近さ0〜1(縁ほど1、体からの距離を体長の12%で割った値)、胸びれ=元データの重み(付け根0〜先1)
#   JSON: {"meshes": {ノード名: {"off": バイト位置, "count": 頂点数, "pp": [+Z側の胸びれの付け根x,y,z], "pn": [-Z側]}}}
import json, struct, sys, glob, os
import numpy as np
from scipy.spatial import cKDTree

meshes_json, meshes_bin, src_dirs, out = sys.argv[1:5]
L = json.load(open(meshes_json))
allpos = np.fromfile(meshes_bin, dtype='<f4')

src = {}
for d in src_dirs.split(':'):
    for fn in glob.glob(os.path.join(d, '**', '*.glb'), recursive=True):
        src.setdefault(os.path.splitext(os.path.basename(fn))[0], fn)

def load(fn):
    b = open(fn, 'rb').read()
    l = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + l])
    bo = 20 + l; bl = struct.unpack('<I', b[bo:bo + 4])[0]; bb = b[bo + 8:bo + 8 + bl]
    def acc(i):
        a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]
        n = {'VEC3': 3, 'VEC2': 2}[a['type']]
        assert a['componentType'] == 5126
        return np.frombuffer(bb, dtype='<f4', count=a['count'] * n, offset=bv.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n)
    attrs = j['meshes'][0]['primitives'][0]['attributes']
    nodes = [n for n in j['nodes'] if 'mesh' in n]
    assert len(nodes) == 1 and not any(k in nodes[0] for k in ('matrix', 'translation', 'rotation', 'scale')), fn
    return {k: acc(v) for k, v in attrs.items() if k in ('_FIN', '_PIV', 'POSITION')}

index = {}
data = bytearray()
report = []
for m in L:
    n = m['count']
    P = allpos[m['off'] // 4: m['off'] // 4 + n * 3].reshape(-1, 3)
    base = m['base'] or m['node']
    fn = src.get(base)
    rec = np.zeros((n, 2), dtype=np.uint8)
    entry = {'off': len(data), 'count': n}
    if fn is None:
        report.append((m['node'], 'NO SOURCE'))
    else:
        d = load(fn)
        if '_FIN' not in d:
            report.append((m['node'], 'no _FIN'))
        else:
            SP, F, PV = d['POSITION'], d['_FIN'], d['_PIV']
            part = np.round(F[:, 0]).astype(int)
            dist, idx = cKDTree(SP).query(P)
            length = SP[:, 0].max() - SP[:, 0].min()
            body = SP[part == 0]
            # ひれ: 体(と目)の点からの距離 → 縁ほど1
            finmask = part == 1
            w_fin = np.zeros(len(SP))
            if finmask.any() and len(body):
                db, _ = cKDTree(np.concatenate([body, SP[part == 6]])).query(SP[finmask])
                w_fin[finmask] = np.clip(db / (0.12 * length), 0, 1)
            # 胸びれの付け根(元データは Z が上の向きで入っているので、模型の向きに直す: (x, z, -y))
            pm = np.stack([PV[:, 0], PV[:, 2], -PV[:, 1]], 1)
            pect = part == 4
            pp = pm[pect & (pm[:, 2] > 0)]; pn = pm[pect & (pm[:, 2] <= 0)]
            if len(pp): entry['pp'] = [round(float(v), 5) for v in pp[0]]
            if len(pn): entry['pn'] = [round(float(v), 5) for v in pn[0]]
            sp = part[idx]
            kind = np.zeros(n, dtype=np.uint8)
            w = np.zeros(n)
            kind[sp == 1] = 1; w[sp == 1] = w_fin[idx][sp == 1]
            pz = pm[idx, 2]
            kind[(sp == 4) & (pz > 0)] = 2; kind[(sp == 4) & (pz <= 0)] = 3
            w[sp == 4] = F[idx, 1][sp == 4]
            rec[:, 0] = kind; rec[:, 1] = np.round(np.clip(w, 0, 1) * 255).astype(np.uint8)
            report.append((m['node'], f'maxdist={dist.max():.5f} fin={int((kind==1).sum())} pect={int((kind>=2).sum())} / {n}'))
    index[m['node']] = entry
    data += rec.tobytes()

js = json.dumps({'meshes': index}, separators=(',', ':')).encode()
pad = (4 - (4 + len(js)) % 4) % 4
with open(out, 'wb') as f:
    f.write(struct.pack('<I', len(js) + pad)); f.write(js + b' ' * pad); f.write(bytes(data))
for r in report: print(*r)
print('bytes', os.path.getsize(out))
