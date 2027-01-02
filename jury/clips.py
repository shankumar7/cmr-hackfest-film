"""College footage, sharpened picture by picture: clips.py name start seconds rate(source pictures kept as they are)"""
import sys,cv2,subprocess,numpy as np; from better import up; import torch; torch.set_num_threads(1)
D='../fest/in/drive/campus/Campus Footage/'; C={'gatefront':(D+'1001512976.mp4',4.7,1.95),'front':(D+'1001460315.mp4',.3,2.0),'tower':(D+'1001512977.mp4',.9,2.2),'road':('../fest/in/drive/top/oldfest.mp4',4.04,3.55)}
n,part,of=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f,t0,d=C[n]; c=cv2.VideoCapture(f); r=c.get(5); c.set(1,round(t0*r)); N=int(d*r); st=max(1,round(r/20)); print(n,r/st,N//st) if part==0 else None
for k in range(N):
    ok,a=c.read()
    if not ok: break
    if k%st or k//st%of!=part: continue
    h=a.shape[0]; a=a[int(.11*h):int(.885*h)] if n=='road' else a; w=1920; e=cv2.resize(up(a),(w,round(a.shape[0]*w/a.shape[1]/2)*2),interpolation=cv2.INTER_AREA); p=cv2.resize(a.astype(np.float32),(e.shape[1],e.shape[0]),interpolation=cv2.INTER_CUBIC); cv2.imwrite(f'src/cl/{n}_{k//st:04d}.png',np.clip(e*.75+p*.25,0,255).astype(np.uint8),[16,1])
