"""Tools for the double exposures: paper, layers, moving noise, fire, dust and lettering. Colours are 0..1, in the order blue, green, red."""
import cv2, numpy as np, functools, os
from PIL import Image, ImageDraw, ImageFont
W=int(os.environ.get('W','960')); H=W*9//16; Q=W/1920; FPS=30; f32=np.float32; cv2.setNumThreads(1)
yy,xx=np.mgrid[:H,:W].astype(f32); U,V=xx/W,yy/H
def rgb(r,g,b): return np.array([b,g,r],f32)/255
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def mix(a,b,k): k=k[...,None] if isinstance(k,np.ndarray) and k.ndim==2 else k; return a+(b-a)*k
def screen(a,b): return 1-(1-np.clip(a,0,1))*(1-np.clip(b,0,1))
def blur(a,s): return cv2.GaussianBlur(a,(0,0),max(s*Q,.01)) if s*Q>.25 else a
def lum(a): return a[...,0]*.11+a[...,1]*.59+a[...,2]*.30
def grade(l,dark,mid,light):                     # a grey picture given three colours
    l=np.clip(l,0,1)[...,None]; return np.where(l<.5,dark+(mid-dark)*l*2,mid+(light-mid)*(l*2-1)).astype(f32)
@functools.lru_cache(24)
def noise(seed,cells,oct=5,w=1024,h=576):       # smooth cloud-like noise that can be tiled sideways
    r=np.random.default_rng(seed); o=np.zeros((h,w),f32); a=1
    for k in range(oct):                         # every octave repeats at the edges, both ways
        c=cells*2**k; q=max(2,round(c*h/w)); g=np.pad(r.random((q,c)).astype(f32),3,mode='wrap'); X,Y=np.meshgrid((np.arange(w)+.5)/w*c+2.5,(np.arange(h)+.5)/h*q+2.5); o+=a*cv2.remap(g,X.astype(f32),Y.astype(f32),cv2.INTER_CUBIC); a*=.52
    o-=o.min(); return o/o.max()
def drift(n,dx,dy,z=1.0,mode=cv2.BORDER_WRAP):  # the noise seen through the frame, moved and scaled
    h,w=n.shape[:2]; s=w/W/z; m=np.array([[s,0,dx*w+(1-1/z)*w/2],[0,s,dy*h+(1-1/z)*h/2]],f32); return cv2.warpAffine(n,m,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=mode)
def fit(im,cx=.5,cy=.5,z=1.0,ang=0,px=.5,py=.5,border=cv2.BORDER_REFLECT):  # picture point (cx,cy) is put at frame point (px,py); z=1 fills the width
    h,w=im.shape[:2]; s=W/w*z; a=np.deg2rad(ang); c,d=np.cos(a)*s,np.sin(a)*s; m=np.array([[c,-d,px*W-(c*cx*w-d*cy*h)],[d,c,py*H-(d*cx*w+c*cy*h)]],f32); big=s<.6
    if big: k=max(1,int(1/s)); return cv2.warpAffine(small(id(im),k,im),m*np.array([[k,k,1],[k,k,1]],f32),(W,H),flags=cv2.INTER_LINEAR,borderMode=border)
    return cv2.warpAffine(im,m,(W,H),flags=cv2.INTER_CUBIC if s>1.1 else cv2.INTER_LINEAR,borderMode=border)
_s={}
def small(i,k,im):
    if (i,k) not in _s: _s[i,k]=cv2.resize(im,(im.shape[1]//k,im.shape[0]//k),interpolation=cv2.INTER_AREA)
    return _s[i,k]
# --- people: face middle and face height in the cut-out
FACE={1:(802,430,400),2:(800,475,484),3:(793,668,817),4:(757,446,490),5:(802,550,540),6:(757,550,763),7:(811,585,653),8:(545,345,560),9:(757,431,451),
      '1a':(555,549,600),'1b':(1110,707,700),'2b':(746,468,630),'3b':(1000,640,640)}
@functools.lru_cache(6)
def person(i):
    a=cv2.imread('cut/8b.png' if i==8 else f'cut/{i}.png',-1).astype(f32)/255; l=lum(a); al=a[...,3]
    if isinstance(i,str): h=al.shape[0]; al=al*(1-ss(.86,.995,np.arange(h)/h)).astype(f32)[:,None]
    elif i!=8:                                     # the picture on the card ends in a circle: let it melt away before that edge
        h,w=al.shape; y,x=np.mgrid[:h,:w]; r=np.hypot(x-w/2,y-h/2)/(h/2); low=np.clip((y-h/2)/(h/2)*3,0,1); al=al*(1-low*ss(.84,.985,r).astype(f32))
        if i==1: al=al*(1-ss(590,690,y+(x-800)*-.05)).astype(f32)
    else: h=al.shape[0]; al=al*(1-ss(.80,.99,np.arange(h)/h)).astype(f32)[:,None]
    v=l[al>.9]; lo,hi=np.percentile(v,1),np.percentile(v,99); l=np.clip((l-lo)/(hi-lo),0,1); return np.dstack([l*al,al]).astype(f32)
LAST=[0]
def stand(i,px,py,fh,ang=0,flip=False):         # the person with the middle of the face at (px,py), the face fh frame heights tall: light and cover
    p=person(i); x,y,h=FACE[i]; s=fh*H/h; LAST[0]=ss(1.25,.85,np.hypot((U-px)*16/9/(fh*.44),(V-py)/(fh*.58)))
    if s<.5: k=max(1,int(1/s)); p=small(('p',i),k,p); s*=k; x/=k; y/=k
    if flip: p=p[:,::-1]; x=p.shape[1]-x
    a=np.deg2rad(ang); c,d=np.cos(a)*s,np.sin(a)*s; m=np.array([[c,-d,px*W-(c*x-d*y)],[d,c,py*H-(d*x+c*y)]],f32); o=cv2.warpAffine(p,m,(W,H),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_LINEAR); al=np.clip(o[...,1],0,1); return np.clip(o[...,0]/np.maximum(al,.02),0,1),al
# --- the sheet the picture lies on
def paper(t,tone,seed=3):
    n=drift(noise(seed,5),.02*t,.01*t); m=drift(noise(seed+1,40,3),.01*t,0); v=1-.16*ss(.35,.95,np.hypot(U-.5,(V-.5)*.8)*1.25); return tone*((.93+.10*n+.035*(m-.5))*v)[...,None]
def dark(t,tone,seed=9):
    n=drift(noise(seed,4),.015*t,-.02*t); m=drift(noise(seed+1,60,3),0,.01*t); return tone*((.25+1.1*n**2+.25*(m-.5))*(1-.6*ss(.3,1,np.hypot(U-.5,V-.5)*1.3)))[...,None]
def fire(t,base=1.0,tall=.5,seed=21,wild=1.0):   # flames rising from the line `base`
    def look(n,x,y): h,w=n.shape; return cv2.remap(n,((x%1)*w).astype(f32),((y%1)*h).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    up=(base-V)/tall; sway=look(noise(seed,6,4),U*.9,V*.5+t*.55)-.5; x=U*1.9+.16*wild*sway*np.clip(up+.25,0,1.3)
    a=look(noise(seed+5,10,4),x,V*.55+t*.85); b=look(noise(seed+9,16,4),x*1.3+.37,V*.8+t*1.45); c=look(noise(seed+2,5,3),U*1.3,V*.15+t*.18)
    k=(a*.55+b*.45)*1.25+.35*(c-.5)-.20-up*.62; k=(1-np.exp(-np.clip(k,0,9)*2.3))*ss(-.10,.02,up)*ss(.0,.25,k+.05)
    return np.dstack([k**7*.42,k**2.6*.66,np.clip(k**1.15*1.05,0,1)]).astype(f32)
def embers(t,n=70,seed=5,y0=1.05,power=1.0):
    r=np.random.default_rng(seed); o=np.zeros((H,W,3),f32)
    for k in range(n):
        x,sp,ph,s,wv=r.random(5); life=(t*(.10+.22*sp)+ph)%1; X=(x+.05*np.sin(t*(1+wv*2)+ph*9)+.06*life)*W; Y=(y0-life*1.15)*H; b=(np.sin(t*(7+9*wv)+ph*20)*.3+.7)*ss(0,.08,life)*(1-ss(.55,1,life)); R=max(1,(1+3.2*s*s)*Q*1.6); cv2.circle(o,(int(X*16),int(Y*16)),int(R*16),(.12*b,.45*b,1.0*b),-1,cv2.LINE_AA,4)
    return np.clip(o+blur(o,9)*1.6,0,1)*power
def dust(n,o,amount=1.0):                        # marks of an old print, new ones twelve times a second
    r=np.random.default_rng(7000+n*12//FPS); m=np.zeros((H,W),f32)
    for _ in range(int(r.integers(2,7))): cv2.circle(m,(int(r.random()*W*16),int(r.random()*H*16)),int((.6+1.8*r.random()**2)*Q*16*1.3),float(r.choice([-1,1])*(.3+.5*r.random())),-1,cv2.LINE_AA,4)
    if r.random()<.30:
        x,y=r.random(2)*[W,H]; a=r.random()*6.3; q=[]
        for k in range(9): q.append([x,y]); x+=np.cos(a)*9*Q*2; y+=np.sin(a)*9*Q*2; a+=(r.random()-.5)*.9
        cv2.polylines(m,[(np.array(q)*16).astype(np.int32)],False,float(r.choice([-.45,.45])),max(1,int(1.3*Q)),cv2.LINE_AA,4)
    o=o+(blur(m,.8)*.45*amount)[...,None]
    s=scratch(); return o+(s*(.5-np.clip(lum(o),0,1))*.34*amount)[...,None]
@functools.lru_cache(1)
def scratch():
    r=np.random.default_rng(12); m=np.zeros((H,W),f32)
    for _ in range(46):
        x,y=r.random(2)*[W,H]; a=r.random()*3.1; l=(20+130*r.random()**2)*Q; cv2.line(m,(int(x),int(y)),(int(x+np.cos(a)*l),int(y+np.sin(a)*l)),float(.25+.6*r.random()),1,cv2.LINE_AA)
    n=cv2.resize(noise(31,150,2),(W,H)); return blur(m,.7)+ss(.80,.92,n)*.55
def finish(o,n,vig=.34,who=0):
    o=np.clip(o,0,1); b=cv2.resize(o,(W//8,H//8),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.GaussianBlur(b,(0,0),46*Q),(W,H)); o=o*.90+b*.11; d=dust(n,o); o=d+(o-d)*(.88*LAST[0])[...,None] if who else d; r=np.hypot(U-.5,(V-.5)*.85); o=o*(1-vig*ss(.30,.72,r))[...,None]
    for c,z in ((0,1.0011),(2,.9989)): o[...,c]=cv2.warpAffine(o[...,c],np.array([[z,0,(1-z)*W/2],[0,z,(1-z)*H/2]],f32),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    g=np.random.default_rng(n).normal(0,1,(H,W)).astype(f32); g=blur(g,1.1)/max(blur(g,1.1).std(),1e-3); o=o+(g*.016)[...,None]; return (np.clip(o,0,1)*255+.5).astype(np.uint8)
# --- lettering: wide set, thin, as in the reference
@functools.lru_cache(40)
def font(f,px): return ImageFont.truetype(f'fonts/{f}.ttf',px)
@functools.lru_cache(200)
def line(s,f,size,track):                        # one line of letters as a cover, 3x fine; size = height of a capital in 1080ths
    K=3; px=int(round(size*Q*K/.70)); F=font(f,px); x=0; pos=[]
    for c in s: pos.append(x); x+=F.getlength(c)+track*px
    im=Image.new('L',(int(x+px*.4),int(px*1.5)),0); d=ImageDraw.Draw(im)
    for c,p in zip(s,pos): d.text((p+px*.1,px*1.1),c,255,font=F,anchor='ls')
    return np.asarray(im,f32)/255,px*.1,px*1.1,x-track*px,K
def write(o,lines,x,y,col,show=1.0,align='l',zoom=1.0,soft=0.0):  # lines: (words, face, size, track, space above); x,y: first base line, in frame parts
    if show<=0: return o
    m=np.zeros((H,W),f32); Y=y*H
    for s,f,size,tr,gap in lines:
        Y+=gap*Q*zoom; a,ox,oy,w,K=line(s,f,size,tr); k=zoom/K; X=x*W-(w*k if align=='r' else w*k/2 if align=='c' else 0); b=cv2.GaussianBlur(a,(0,0),max(.01,.42/k)) if k<1 else a; m=np.maximum(m,cv2.warpAffine(b,np.array([[k,0,X-ox*k],[0,k,Y-oy*k]],f32),(W,H),flags=cv2.INTER_LINEAR))
    if soft: m=blur(m,soft)
    return mix(o,np.broadcast_to(col,o.shape),m*show)
def width(s,f,size,tr): a,_,_,w,K=line(s,f,size,tr); return w/K/W
