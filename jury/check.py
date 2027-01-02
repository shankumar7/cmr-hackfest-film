import cv2,numpy as np,sys
f=sys.argv[1]; c=cv2.VideoCapture(f); fps=c.get(5); p=None; d=[]; L=[]; keep={}
while True:
    ok,a=c.read()
    if not ok: break
    n=len(L); g=cv2.cvtColor(cv2.resize(a,(320,180),interpolation=3),6).astype(np.float32); L.append(g.mean()); d.append(0 if p is None else float(np.abs(g-p).mean())); p=g
    t=n/fps
    if any(abs(t-(6+5*k+4))<.5/fps for k in range(9)): keep[int((t-6)//5)+1]=a
d=np.array(d); print(len(d),'frames',round(len(d)/fps,2),'s',a if a is None else '',int(c.get(3)),'x',int(c.get(4)))
cut=[round(i/fps,2) for i in range(1,len(d)) if d[i]>3.5*max(np.median(d[max(0,i-12):i+13]),.5) and d[i]>6]; print('cuts',cut); want=[4,6]+[x for k in range(9) for x in (8+5*k,11+5*k)]+[51,55,59]; print('missing',[x for x in want if not any(abs(x-y)<.04 for y in cut)],'not on a beat',[y for y in cut if abs(y-round(y))>.04])
j=[(round(i/fps,2),round(float(d[i]),1)) for i in range(1,len(d)) if d[i]>2.2*np.median(d[max(0,i-12):i+13])+1 and not any(abs(i/fps-y)<.06 for y in cut)]; print('other jumps',j[:12]); print('dark frames',sum(x<2 for x in L[:-20]),'last',round(L[-1],1))
v=[cv2.resize(x,(960,540),interpolation=3) for _,x in sorted(keep.items())]; print('tracks kept',sorted(keep))
cv2.imwrite('faces.png',cv2.vconcat([cv2.hconcat(v[k:k+3]) for k in (0,3,6)]))
