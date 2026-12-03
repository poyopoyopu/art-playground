# RAINBOW RIVER: 体の模様の合わせ目(お腹のふち)に出る点線を消すための印を fish.glb に入れる(2026-12-03)
# 画像も頂点も触らない。JSONだけを書き換える:
#  - サンプラーを CLAMP(端で止める)に。体の模様の上端(v=0)が、画像の下端(透明)と混ざらないように
#  - 各マテリアルの extras.bodyV に「体の模様の帯(画像の上の、横いっぱいに不透明な行)の下端」を 0..1 で入れる。
#    ページは、この帯の中を読む所だけ不透明として扱う(ひれの島は帯より下にあるので変わらない)
# 使い方: python3 fix_seams.py 元.glb 出力.glb
import json, struct, io, sys
import numpy as np
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
d = open(src, 'rb').read()
L = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20+L])
rest = d[20+L:]   # BINチャンク(ヘッダごと)はそのまま
binStart = 20 + L + 8; binLen = struct.unpack('<I', d[20+L:24+L])[0]
BIN = d[binStart:binStart+binLen]
def body_v(img_index):
    im = J['images'][img_index]; bv = J['bufferViews'][im['bufferView']]
    A = np.array(Image.open(io.BytesIO(BIN[bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']])).convert('RGBA'))[:, :, 3]
    rb = -1
    for y in range(A.shape[0]):
        if (A[y] > 250).mean() > 0.995: rb = y
        else: break
    return (rb + 1) / A.shape[0] if rb >= 4 else 0.0
cache = {}; out = []
for m in J['materials']:
    t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture', {}).get('index')
    if t is None: continue
    tex = J['textures'][t]; s = tex.get('source', tex.get('extensions', {}).get('EXT_texture_webp', {}).get('source'))
    if s not in cache: cache[s] = body_v(s)
    m.setdefault('extras', {})['bodyV'] = round(cache[s], 5); out.append((m['name'], round(cache[s] * 320, 1)))
for s in J.get('samplers', []): s['wrapS'] = 33071; s['wrapT'] = 33071
js = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode()
while len(js) % 4: js += b' '
glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + len(rest)) + struct.pack('<II', len(js), 0x4E4F534A) + js + rest
open(dst, 'wb').write(glb)
print(len(out), 'materials', 'glb', len(d), '->', len(glb)); print(out[:6], [o for o in out if o[1] < 150])
