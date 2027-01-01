"""A circuit board and a hall of servers, drawn here: nobody else's picture."""
import cv2, numpy as np
r=np.random.default_rng(4); f32=np.float32; A=cv2.LINE_AA
def board():
    w,h=3200,2000; G=20; gw,gh=w//G,h//G; used=np.zeros((gh,gw),bool); a=np.full((h,w),.20,f32); p=lambda x,y:(int(x*G+G/2),int(y*G+G/2)); chips=[]
    for cw,ch,n in ((26,26,2),(18,12,5),(8,14,9),(6,6,14),(3,5,46)):
        for _ in range(n*6):
            x,y=int(r.integers(3,gw-cw-3)),int(r.integers(3,gh-ch-3))
            if used[y-2:y+ch+2,x-2:x+cw+2].any(): continue
            used[y:y+ch,x:x+cw]=True; chips.append((x,y,cw,ch)); n-=1
            if n<=0: break
    for k in range(900):                         # the tracks: runs side by side that turn by half right angles
        x,y=int(r.integers(1,gw-1)),int(r.integers(1,gh-1)); d=int(r.integers(8)); D=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]; q=[(x,y)]
        if used[y,x]: continue
        L=int(r.integers(10,70)); turn=int(r.integers(5,16))
        for s in range(L):
            if s and s%turn==0: d=(d+int(r.choice([-1,1])))%8
            for e in (d,(d+1)%8,(d-1)%8):
                X,Y=q[-1][0]+D[e][0],q[-1][1]+D[e][1]
                if 0<X<gw-1 and 0<Y<gh-1 and not used[Y,X]: q.append((X,Y)); used[Y,X]=True; d=e; break
            else: break
        if len(q)<4: continue
        t=int(r.choice([4,5,5,7,10])); P=np.array([p(*c) for c in q],np.int32); cv2.polylines(a,[P+3],False,.10,t+3,A); cv2.polylines(a,[P],False,float(.50+.16*r.random()),t,A)
        for c in (q[0],q[-1]): cv2.circle(a,p(*c),9,.86,-1,A); cv2.circle(a,p(*c),4,.08,-1,A)
    for x,y,cw,ch in chips:
        x0,y0=p(x,y); x1,y1=p(x+cw-1,y+ch-1); cv2.rectangle(a,(x0-4,y0+10),(x1+18,y1+18),.05,-1,A)
        if cw>4:
            for k in range(x0+8,x1-4,16): cv2.rectangle(a,(k,y0-12),(k+7,y0+4),.88,-1); cv2.rectangle(a,(k,y1-4),(k+7,y1+12),.88,-1)
            for k in range(y0+8,y1-4,16): cv2.rectangle(a,(x0-12,k),(x0+4,k+7),.88,-1); cv2.rectangle(a,(x1-4,k),(x1+12,k+7),.88,-1)
            cv2.rectangle(a,(x0,y0),(x1,y1),float(.13+.08*r.random()),-1); cv2.rectangle(a,(x0,y0),(x1,y1),.34,2); cv2.circle(a,(x0+20,y0+20),7,.42,-1,A)
            if cw>16: cv2.rectangle(a,(x0+60,y0+60),(x1-60,y1-60),.56,-1); cv2.rectangle(a,(x0+60,y0+60),(x1-60,y1-60),.80,3)
            else:
                for k in range(3): cv2.line(a,(x0+30,y0+44+k*16),(x0+30+int(r.integers(30,70)),y0+44+k*16),.46,4,A)
        else: cv2.rectangle(a,(x0,y0),(x1,y1),.62,-1); cv2.rectangle(a,(x0,y0),(x1,y0+16),.95,-1); cv2.rectangle(a,(x0,y1-16),(x1,y1),.95,-1)
    for _ in range(26):
        x,y=r.integers(2,gw-2),r.integers(2,gh-2); R=int(r.integers(34,62))
        if used[max(0,y-3):y+4,max(0,x-3):x+4].mean()<.35: c=p(x,y); cv2.circle(a,(c[0]+8,c[1]+12),R,.05,-1,A); cv2.circle(a,c,R,.74,-1,A); cv2.circle(a,c,R-7,.46,-1,A); cv2.ellipse(a,c,(R-7,R-7),0,200,300,.16,-1,A)
    g=np.hypot(*(np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h)))); a=a*(1.10-.25*g)+r.normal(0,.012,(h,w)); cv2.imwrite('src/pcb.jpg',(np.clip(a,0,1)*255).astype(np.uint8),[1,94])
def hall():
    N=9; w,h=420*N,1500; t=np.full((h,w),.045,f32); led=np.zeros((h,w),f32)
    for k in range(N):
        x=k*420; cv2.rectangle(t,(x+10,20),(x+408,h-20),.16,5,A); y=44
        while y<h-70:
            u=int(r.choice([26,26,26,52,78])); cv2.rectangle(t,(x+26,y),(x+392,y+u-5),float(.07+.07*r.random()),-1); cv2.line(t,(x+26,y),(x+392,y),.24,2)
            if r.random()<.62:
                for c in range(x+120,x+380,13): cv2.line(t,(c,y+6),(c,y+u-11),.035,5)
            for c in range(int(r.integers(1,9))): cv2.circle(led,(x+38+c*11,y+u//2),4,float(.5+.5*r.random()),-1,A)
            if r.random()<.3: cv2.rectangle(led,(x+300+int(r.integers(60)),y+7),(x+318+int(r.integers(70)),y+u-13),.55,-1)
            y+=u
    t=np.clip(t+led,0,1); W,H=3200,1800; o=np.zeros((H,W),f32); cx,cy=W*.5,H*.47; far,near=.085,1.9
    def wall(s): X=lambda z:cx+s*W*.36*z; T=lambda z:cy-H*.50*z; B=lambda z:cy+H*.44*z; return np.array([[X(near),T(near)],[X(far),T(far)],[X(far),B(far)],[X(near),B(near)]],f32)
    for s in (-1,1):
        M=cv2.getPerspectiveTransform(np.array([[0,0],[w,0],[w,h],[0,h]],f32),wall(s)); q=cv2.warpPerspective(cv2.GaussianBlur(t,(0,0),1.2),M,(W,H),flags=cv2.INTER_AREA); dd=cv2.warpPerspective(np.tile(np.linspace(1,.55,w,dtype=f32),(h,1)),M,(W,H)); o=np.maximum(o,q*dd*1.25)
        F=wall(s).copy(); F[:,1]=2*(cy+H*.44*np.array([near,far,far,near]))-F[:,1]; M=cv2.getPerspectiveTransform(np.array([[0,0],[w,0],[w,h],[0,h]],f32),F); q=cv2.warpPerspective(t,M,(W,H)); o=np.maximum(o,cv2.GaussianBlur(q,(0,0),9)*.30*(o<.001))
    y,x=np.mgrid[:H,:W]; o+=.22*np.exp(-(((x-cx)/(W*.075))**2+((y-cy)/(H*.10))**2)).astype(f32); o=o+cv2.GaussianBlur(o,(0,0),14)*.5+cv2.GaussianBlur(o,(0,0),70)*.45; cv2.imwrite('src/rack.jpg',(np.clip(o,0,1)*255).astype(np.uint8),[1,94])
if __name__=='__main__': board(); hall()
