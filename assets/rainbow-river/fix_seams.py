# RAINBOW RIVER: 体の模様の合わせ目(お腹のふち)に出る点線を消す
# 体の帯(画像の上の、横いっぱいに不透明な行)の下端を、すぐ下の透明な所へ数ドット塗り広げる(ひれの島には届かない範囲で)。
# あわせてサンプラーを「端で止める」(CLAMP)にして、上端が画像の下端(透明)と混ざらないようにする。頂点は触らない(fins.binはそのまま使える)
import json, struct, io, sys
import numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
d = open(src, 'rb').read()
L = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20+L])
binStart = 20 + L + 8; binLen = struct.unpack('<I', d[20+L:24+L])[0]
BIN = d[binStart:binStart+binLen]
imgBV = {im['bufferView'] for im in J['images']}
newImg = {}
tot0 = tot1 = 0; report = []
for ii, im in enumerate(J['images']):
    bv = J['bufferViews'][im['bufferView']]
    raw = BIN[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
    pic = Image.open(io.BytesIO(raw)).convert('RGBA'); a = np.array(pic); A = a[:, :, 3]
    h, w = A.shape
    rb = -1
    for y in range(h):
        if (A[y] > 250).mean() > 0.97: rb = y
        else: break
    if rb < 4:
        newImg[im['bufferView']] = raw; report.append((im['name'], 'skip')); continue
    filled = 0
    # ひれ(体の帯より下の、少しでも不透明な所)から上下左右斜めに4ドット以内には塗らない
    fin = np.zeros_like(A, dtype=bool); fin[rb + 1:] = A[rb + 1:] > 8
    near = fin.copy()
    R = 4
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            if dx * dx + dy * dy > R * R: continue
            sh = np.zeros_like(fin)
            ys0, ys1 = max(0, dy), h + min(0, dy); xs0, xs1 = max(0, dx), w + min(0, dx)
            sh[ys0:ys1, xs0:xs1] = fin[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            near |= sh
    for x in range(w):
        for k in range(1, 11):
            y = rb + k
            if y >= h or near[y, x] or A[y, x] > 8: break
            a[y, x, :3] = a[rb, x, :3]; a[y, x, 3] = 255; filled += 1
    out = io.BytesIO(); Image.fromarray(a).save(out, 'WEBP', quality=90, alpha_quality=100, method=6)
    nb = out.getvalue(); newImg[im['bufferView']] = nb
    tot0 += len(raw); tot1 += len(nb); report.append((im['name'], rb, filled))
# buffer 0 を並べ直す(画像の差し替えで長さが変わるため)。meshopt の圧縮データ(拡張側の buffer 0 参照)も一緒に動かす
regions = []
for i, bv in enumerate(J['bufferViews']):
    if bv.get('buffer') == 0: regions.append((bv.get('byteOffset', 0), 'bv', i))
    e = bv.get('extensions', {}).get('EXT_meshopt_compression')
    if e and e['buffer'] == 0: regions.append((e.get('byteOffset', 0), 'mo', i))
regions.sort()
nb = bytearray()
for off, kind, i in regions:
    bv = J['bufferViews'][i]
    while len(nb) % 16: nb.append(0)
    if kind == 'bv':
        data = newImg[i] if i in imgBV else BIN[off:off + bv['byteLength']]
        bv['byteOffset'] = len(nb); bv['byteLength'] = len(data)
    else:
        e = bv['extensions']['EXT_meshopt_compression']; data = BIN[off:off + e['byteLength']]
        e['byteOffset'] = len(nb)
    nb += data
while len(nb) % 4: nb.append(0)
J['buffers'][0]['byteLength'] = len(nb)
for s in J.get('samplers', []): s['wrapS'] = 33071; s['wrapT'] = 33071
js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode()
while len(js) % 4: js += b' '
glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(nb)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(nb), 0x004E4942) + bytes(nb)
open(dst, 'wb').write(glb)
print('images', len(J['images']), 'bytes', tot0, '->', tot1, 'glb', len(d), '->', len(glb))
print([r for r in report if r[1] == 'skip'], report[:4])
