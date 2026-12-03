# 新しい14種の色相を測り、テクスチャを512x320 WebPに縮める
import json,struct,io,sys,colorsys
import numpy as np
from PIL import Image
K='/home/claude/art-playground/assets/fish-kit/fish/'
IDS=['aji','isaki','isaki_young','kamasu','kasago','kuchibuto','kurodai','madai','magochi','mebaru','onagagure','shibudai','suzuki','tachiuo']
out={}
for i in IDS:
    b=open(K+i+'.glb','rb').read()
    l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); bb=b[20+l+8:]
    bv=j['bufferViews'][j['images'][0]['bufferView']]
    I=Image.open(io.BytesIO(bb[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']])).convert('RGBA')
    A=np.asarray(I).astype(float)/255
    m=A[:,:,3]>0.9
    rgb=A[:,:,:3][m]
    mx=rgb.max(1); mn=rgb.min(1); s=np.where(mx>0,(mx-mn)/np.maximum(mx,1e-6),0); v=mx
    sv=s*v
    th=np.quantile(sv,0.75); sel=rgb[sv>=th]
    hs=np.array([colorsys.rgb_to_hsv(*p)[0] for p in sel])*2*np.pi
    hue=(np.degrees(np.arctan2(np.sin(hs).mean(),np.cos(hs).mean()))+360)%360
    R=np.hypot(np.sin(hs).mean(),np.cos(hs).mean())
    I.resize((512,320),Image.LANCZOS).save(f'tex_{i}.webp','WEBP',quality=85,method=6)
    sw=j['nodes'][0]['extras']['swim']
    out[i]={'hue':round(float(hue),1),'R':round(float(R),2),'satq':round(float(th),3),'name':sw['name'],'len':sw['length']}
    print(i,out[i])
json.dump(out,open('meta.json','w'),ensure_ascii=False,indent=1)
