"""The people of the cards, cut out of the flat navy disc behind them: sharpened, nothing in the faces is invented."""
import cv2, numpy as np; from better import enhance
C={1:(409,565,255),9:(385,565,255)}
for i in range(1,10):
    a=cv2.imread(f'in/t{i}.png').astype(np.float32); cx,cy,r=C.get(i,(369,549,255)); y0,y1,x0,x1=cy-r,cy+r,cx-r,cx+r; a=a[y0:y1,x0:x1]; bg=a[20:30,r-10:r+10].reshape(-1,3).mean(0)
    K=3; b=enhance(a,size=K)[0].astype(np.float32); d=np.sqrt(((b-bg)**2).sum(2)); yy,xx=np.mgrid[:b.shape[0],:b.shape[1]]; rr=np.hypot(xx-r*K,yy-r*K)
    near=((d<9)|(rr>(r-5)*K)).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(near,connectivity=4); out=np.zeros(n,bool)
    for k in range(1,n): out[k]=s[k,4]>(900 if i!=5 else 4000)
    back=out[l]
    # soft edge: how far the colour has left the navy, against the colour a little further in
    inner=cv2.erode((~back).astype(np.uint8),np.ones((3,3),np.uint8),iterations=4).astype(bool); w=inner.astype(np.float32); f=cv2.GaussianBlur(b*w[...,None],(0,0),6)/(cv2.GaussianBlur(w,(0,0),6)[...,None]+1e-4); v=f-bg; al=((b-bg)*v).sum(2)/((v*v).sum(2)+1e-3); al=np.where(inner,1,np.clip(al*1.08-.04,0,1)); al[back&(d<5)]=0; al[rr>(r-5)*K]=0
    al=cv2.GaussianBlur(al.astype(np.float32),(0,0),.8); rgb=np.where((al>.02)[...,None],np.clip((b-bg*(1-al[...,None]))/np.maximum(al[...,None],.15),0,255),f); rgb=np.where(inner[...,None],b,rgb)
    cv2.imwrite(f'cut/{i}.png',np.dstack([rgb,al*255]).clip(0,255).astype(np.uint8))
v=[]
for i in range(1,10):
    a=cv2.imread(f'cut/{i}.png',-1).astype(np.float32); m=a[...,3:]/255; o=a[...,:3]*m+np.array([200,222,228])*(1-m); v.append(cv2.resize(o,(620,620),interpolation=3))
cv2.imwrite('cut.png',cv2.vconcat([cv2.hconcat(v[k:k+5]) for k in (0,)]+[cv2.hconcat(v[5:]+[v[0]*0])]).astype(np.uint8))
