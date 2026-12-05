# LUMEN(光の紋)のガラスを計算する。クロちゃん作 2026-12-06
# 床に結びたい紋様(6種)から、光を集めてその紋様を描くガラスの面の傾き(勾配)を逆算する。
# 手順: 紋様の明るさ = 光の密度。窓(尖頭アーチ)を通る一様な光を、ポアソン方程式で少しずつ動かして
#       紋様の密度に合わせる(輸送) → 各点の行き先からスネルの法則で面の傾きを決める → 最小二乗で面を作る
# 出力: glass.bin (Uint16、6種 × [gx,gy] × GH × GW)、glass.json(スケール)
# 2026-12-06 段階2: 礼拝堂の壁の窓(下端は床から1.6m)に、斜め上から光が差し込み、窓から4m先の床に紋を結ぶ形に計算し直した。
#   座標(ガラス基準): x=横、y=下向き、z=部屋の奥へ。窓の中心が原点。床は y=HB+WH/2 の平面
#   面の傾きは、ガラスの中の光の向き ig と出ていく向き d から、法線 ∝ NG*ig − d(スネルの法則のベクトル形)
import numpy as np, json, sys
from PIL import Image, ImageDraw, ImageFilter
from scipy.fft import dctn, idctn
from scipy.ndimage import zoom
rng=np.random.default_rng(7)
S=1200;C=S/2
def canvas(): im=Image.new('L',(S,S));return im,ImageDraw.Draw(im)
def finish(im,blur=3):
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(blur)),float)/255
    yy,xx=np.mgrid[0:S,0:S];r=np.hypot(xx-C,yy-C)/(S/2)
    return a*np.clip(1.15-r,0,1)**.5
def poly(d,r,n,rot,w,step=1,v=255,cx=C,cy=C):
    d.line([(cx+r*np.cos(rot+2*np.pi*k*step/n),cy+r*np.sin(rot+2*np.pi*k*step/n)) for k in range(n+1)],fill=v,width=w,joint='curve')
def star12():
    im,d=canvas()
    poly(d,520,12,0,7,5);poly(d,520,12,np.pi/12,5,5,200);poly(d,360,12,0,6,5);poly(d,360,24,0,4,1,170)
    poly(d,220,12,np.pi/12,6,5)
    for r,w,v in((560,5,190),(440,3,140),(300,3,150),(170,3,140)):d.ellipse((C-r,C-r,C+r,C+r),outline=v,width=w)
    return finish(im)
def star8():
    im,d=canvas();cs=150
    for i in range(-5,6):
        for j in range(-5,6):
            if (i+j)%2:continue
            x,y=C+i*cs,C+j*cs
            d.line([(x+(cs*.52 if k%2==0 else cs*.3)*np.cos(np.pi*k/8),y+(cs*.52 if k%2==0 else cs*.3)*np.sin(np.pi*k/8)) for k in range(17)],fill=255,width=6,joint='curve')
            d.ellipse((x-14,y-14,x+14,y+14),outline=230,width=5)
    return finish(im)
def rose():
    im,d=canvas()
    for k in range(16):
        a=2*np.pi*k/16
        for r0,r1,w in((90,300,5),(300,540,4)):
            pts=[]
            for t in np.linspace(0,1,40):
                r=r0+(r1-r0)*t;aa=a+np.sin(t*np.pi)*(np.pi/16)*(1 if r0==90 else .6)
                pts.append((C+r*np.cos(aa),C+r*np.sin(aa)))
            d.line(pts,fill=255,width=w);d.line([(2*C-x if False else C+(px-C)*np.cos(0)-0,py) for px,py in []] or pts[:1],fill=0)
            pts2=[(C+np.hypot(px-C,py-C)*np.cos(2*a-np.arctan2(py-C,px-C)),C+np.hypot(px-C,py-C)*np.sin(2*a-np.arctan2(py-C,px-C))) for px,py in pts]
            d.line(pts2,fill=255,width=w)
    for r,w in((90,6),(300,5),(545,6),(40,8)):d.ellipse((C-r,C-r,C+r,C+r),outline=255,width=w)
    return finish(im)
def asanoha():
    im,d=canvas();a=170;h=a*np.sqrt(3)/2
    for j in range(-6,7):
        for i in range(-6,7):
            cx=C+i*a+(j%2)*a/2;cy=C+j*h
            hexv=[(cx+a/np.sqrt(3)*np.cos(np.pi/6+k*np.pi/3),cy+a/np.sqrt(3)*np.sin(np.pi/6+k*np.pi/3)) for k in range(6)]
            for k in range(6):
                p,q=hexv[k],hexv[(k+1)%6];m=((p[0]+q[0])/2,(p[1]+q[1])/2)
                d.line([(cx,cy),p],fill=255,width=4)
                gx,gy=(cx+p[0]+q[0])/3,(cy+p[1]+q[1])/3
                for v in(p,q,(cx,cy)):d.line([(gx,gy),v],fill=200,width=3)
    return finish(im,2.5)
def shippo():
    im,d=canvas();r=120
    for i in range(-6,7):
        for j in range(-6,7):
            for cx,cy in((C+i*2*r,C+j*2*r),(C+i*2*r+r,C+j*2*r+r)):
                d.ellipse((cx-r*1.414,cy-r*1.414,cx+r*1.414,cy+r*1.414),outline=235,width=5)
    return finish(im,2.5)
def waves():
    im,d=canvas()
    for r in range(40,580,38):d.ellipse((C-r,C-r,C+r,C+r),outline=int(150+105*abs(np.sin(r*.02))),width=5)
    for k in range(3):
        a=2*np.pi*k/3;cx,cy=C+230*np.cos(a),C+230*np.sin(a)
        for r in range(30,200,34):d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=150,width=3)
    return finish(im)
PATS=[star12,star8,rose,asanoha,shippo,waves]
# ---- 輸送
TW=200                      # 床の目標の解像度
GW,GH=224,448               # ガラスの解像度(窓: 幅1.6m × 高さ3.2m)
WW,WH=1.6,3.2;HW=.8;RISE=1.05;YS=WH-RISE*1.2
def archmask(u,v):          # u:横(-.8..+.8) v:下から(0..3.2)
    R=(HW*HW+RISE*RISE)/(2*HW)
    inr=(np.abs(u)<HW)&(v<YS)
    ina=(v>=YS)&(np.hypot(u-(HW-R),v-YS)<R)&(np.hypot(u-(R-HW),v-YS)<R)
    return inr|ina
def poisson(D):
    c=dctn(D,norm='ortho');ky=np.arange(D.shape[0])[:,None];kx=np.arange(D.shape[1])[None]
    den=2*(np.cos(np.pi*kx/D.shape[1])-1)+2*(np.cos(np.pi*ky/D.shape[0])-1);den[0,0]=1
    c=c/den;c[0,0]=0;return idctn(c,norm='ortho')
def splat(P,w,W,H):
    x=np.clip(P[:,0]-.5,0,W-1.001);y=np.clip(P[:,1]-.5,0,H-1.001)
    x0=x.astype(int);y0=y.astype(int);fx=x-x0;fy=y-y0;r=np.zeros(W*H)
    for dx,dy,k in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):r+=np.bincount((y0+dy)*W+x0+dx,w*k,W*H)
    return r.reshape(H,W)
def samp(F,P):
    H,W=F.shape;x=np.clip(P[:,0]-.5,0,W-1.001);y=np.clip(P[:,1]-.5,0,H-1.001)
    x0=x.astype(int);y0=y.astype(int);fx=x-x0;fy=y-y0
    return F[y0,x0]*(1-fx)*(1-fy)+F[y0,x0+1]*fx*(1-fy)+F[y0+1,x0]*(1-fx)*fy+F[y0+1,x0+1]*fx*fy
SX,SY=GW*2,GH*2
iu,iv=np.meshgrid((np.arange(SX)+.5)/SX,(np.arange(SY)+.5)/SY)
U=(iu-.5)*WW;V=(1-iv)*WH
M=archmask(U,V).ravel()
FLOOR=4.4;HB=1.6;YF=HB+WH/2;ZC=4.4;NG=1.52
IO=np.array([0,YF,ZC]);IO=IO/np.linalg.norm(IO)   # 外の光の向き(窓の中心→床の紋の中心を、まっすぐ抜ける角度)
ci=IO[2];k=1-(1/NG)**2*(1-ci*ci);IG=IO/NG+(np.sqrt(k)-ci/NG)*np.array([0,0,1.])  # 平らな外側の面で屈折した、ガラスの中の向き
out=[];meta=[]
for pi,fn in enumerate(PATS):
    img=Image.fromarray((fn()*255).astype(np.uint8)).resize((TW,TW),Image.LANCZOS)
    if pi==0:Image.fromarray(np.asarray(img)).save('/tmp/lumen_t0.png')
    tgt=np.asarray(img,float)/255;tgt=tgt*.9+.06;tgt/=tgt.mean()
    P=np.stack([iu.ravel()*TW,iv.ravel()*TW],1)
    w=M*(TW*TW/M.sum())
    for it in range(1000):
        rho=splat(P,w,TW,TW);phi=poisson(rho-tgt);gy_,gx_=np.gradient(phi)
        st=.5 if it<700 else .25
        P[:,0]+=st*samp(gx_,P);P[:,1]+=st*samp(gy_,P);P=np.clip(P,0,TW)
    err=np.abs(rho-tgt).mean()
    s=np.stack([U.ravel(),-(V.ravel()-WH/2)],1)                      # ガラス上の点(m)、下向きを+
    t=(P/TW-.5)*FLOOR                                                  # 床の上の行き先(横, 奥行き)
    T3=np.stack([t[:,0],np.full(len(t),YF),ZC+t[:,1]],1)
    S3=np.stack([s[:,0],s[:,1],np.zeros(len(s))],1)
    d=T3-S3;d/=np.linalg.norm(d,axis=1,keepdims=True)
    N=NG*IG[None]-d
    hx=(-N[:,0]/N[:,2]).reshape(SY,SX);hy=(-N[:,1]/N[:,2]).reshape(SY,SX)
    # 段階1(光が正面から当たる)では、傾きの場を最小二乗で一枚の面に整えていた。
    # 段階2の斜めの光では、整えると床の上で平均80cmずれて紋が崩れる(2026-12-06に確認)ので、傾きの場をそのまま使う
    gx2,gy2=hx,hy
    gx2=zoom(gx2,(GH/SY,GW/SX),order=1);gy2=zoom(gy2,(GH/SY,GW/SX),order=1)
    lo=float(min(gx2.min(),gy2.min()));hi=float(max(gx2.max(),gy2.max()))
    out.append(np.round((np.stack([gx2,gy2])-lo)/(hi-lo)*65535).astype('<u2'))
    meta.append([lo,hi]);print(fn.__name__,'誤差',round(err,4),flush=True)
np.stack(out).tofile('glass.bin')
json.dump({'W':GW,'H':GH,'n':len(PATS),'names':[f.__name__ for f in PATS],'range':meta,'glassW':WW,'glassH':WH,'floor':FLOOR,'hb':HB,'yf':YF,'zc':ZC,'ng':NG,'io':IO.tolist()},open('glass.json','w'))
