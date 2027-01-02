"""The photographs found by the college: sharpened, and the people cut out of their rooms."""
import cv2,numpy as np,onnxruntime as ort; from better import enhance
S=ort.InferenceSession('web/m/isnet.onnx',providers=['CPUExecutionProvider'])
def mask(a):
    x=cv2.resize(a,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32); x=(x/x.max()-.5).transpose(2,0,1)[None]; m=S.run(None,{S.get_inputs()[0].name:x})[0][0,0]; m=(m-m.min())/(m.max()-m.min()); return cv2.resize(m,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
#        file   crop x0 y0 x1 y1   times
for n,(f,c,k) in {'1b':('web/u/1d',(0,0,709,805),3),'1a':('web/u/1b',(0,0,400,400),4),'2b':('web/u/2c',(0,0,768,1024),2),'3b':('web/u/3a',(0,0,290,298),5)}.items():
    a=cv2.imread(f)[c[1]:c[3],c[0]:c[2]]; o,d=enhance(a,size=k); m=np.clip(mask(o),0,1); m=np.clip((m-.08)/.86,0,1); m=m**1.15
    f32=o.astype(np.float32); w=(m>.97).astype(np.float32); near=cv2.GaussianBlur(f32*w[...,None],(0,0),7)/(cv2.GaussianBlur(w,(0,0),7)[...,None]+1e-3); e=np.clip(1-m,0,1)[...,None]*(m>.02)[...,None]; o=f32*(1-e)+near*e          # the edge takes the colour of the person, not of the room
    cv2.imwrite(f'cut/{n}.png',np.dstack([o,m*255]).clip(0,255).astype(np.uint8)); print(n,o.shape,round(float(d),2))
v=[]
for n in ('1b','1a','2b','3b'):
    a=cv2.imread(f'cut/{n}.png',-1).astype(np.float32); m=a[...,3:]/255; o=a[...,:3]*m+np.array([200,215,222])*(1-m); s=700/o.shape[0]; v.append(cv2.resize(o,None,fx=s,fy=s,interpolation=3))
cv2.imwrite('s1.png',cv2.hconcat(v).astype(np.uint8))
