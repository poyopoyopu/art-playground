# 新しい魚の色相を測り、テクスチャを512x320 WebPに縮める(make-fish2/prep.py と同じ測り方)
import json,struct,io,sys,colorsys,glob,os
import numpy as np
from PIL import Image
K=sys.argv[1]; OUT=sys.argv[2]
IDS=sorted(os.path.basename(f)[:-7] for f in glob.glob(K+'/*_lo.glb'))
out={}
for i in IDS:
    if not os.path.exists(f'{K}/{i}.glb'): continue
    b=open(f'{K}/{i}.glb','rb').read()
    l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); bb=b[20+l+8:]
    if not j.get('images'): continue
    bv=j['bufferViews'][j['images'][0]['bufferView']]
    I=Image.open(io.BytesIO(bb[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']])).convert('RGBA')
    A=np.asarray(I).astype(float)/255
    m=A[:,:,3]>0.9
    rgb=A[:,:,:3][m]
    mx=rgb.max(1); mn=rgb.min(1); s=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0); v=mx
    sv=s*v
    th=np.quantile(sv,0.75); sel=rgb[sv>=th]
    hs=np.array([colorsys.rgb_to_hsv(*p)[0] for p in sel[::max(1,len(sel)//20000)]])*2*np.pi
    hue=(np.degrees(np.arctan2(np.sin(hs).mean(),np.cos(hs).mean()))+360)%360
    R=np.hypot(np.sin(hs).mean(),np.cos(hs).mean())
    I.resize((512,320),Image.LANCZOS).save(f'{OUT}/tex_{i}.webp','WEBP',quality=85,method=6)
    nd=[n for n in j['nodes'] if 'mesh' in n][0]
    sw=nd['extras']['swim']
    out[i]={'hue':round(float(hue),1),'R':round(float(R),2),'satq':round(float(th),3),'name':sw['name'],'len':sw['length'],'size':I.size}
    print(i,out[i])
json.dump(out,open(f'{OUT}/meta_all.json','w'),ensure_ascii=False,indent=1)
