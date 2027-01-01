"""CMR Hackfest 4.0: the jury. 59 seconds, one beat a second; every cut is on a beat."""
import sys; from kit import *
END=59
import json; J={int(k):v for k,v in json.load(open('people.json')).items()}      # for each track: tr (teams), n (name, line by line), r (role), f (one fact, or null)
INK,PALE=rgb(44,50,50),rgb(226,226,214)
CREAM,MIST,ICE=rgb(232,234,218),rgb(222,227,220),rgb(205,222,226)
def card(o,i,t,x,y,col,whole):                   # t: seconds since this person's five began
    j=J[i]; a=ss(.10,.55,t); o=write(o,[(f'TRACK {i}','t',19,.30,0)],x,y,col,a); o=write(o,[(j['tr'],'t',15.5,.18,0)],x+width(f'TRACK {i}','t',19,.30)+.020,y,col,a*.85); k=[(n,'m',34,.16,66 if q==0 else 56) for q,n in enumerate(j['n'])]; o=write(o,k,x,y,col,ss(.25,.75,t)); y+=(66+56*(len(k)-1))/1080
    if whole: b=ss(2.05,2.5,t); k=[(n,'r',19.5,.08,55 if q==0 else 37) for q,n in enumerate(j['r'])]; o=write(o,k,x,y,col,b*.95); y+=(55+37*(len(k)-1))/1080; o=write(o,[(j['f'],'s',21,.04,60)],x,y,col,ss(2.35,2.8,t)*.92) if j['f'] else o
    return o
@functools.lru_cache(40)
def pic(k,crop=None):
    import glob; a=cv2.imread(glob.glob(f'src/{k}.jpg')[0]); h,w=a.shape[:2]
    if crop: x0,y0,x1,y1=crop; a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
    if a.shape[1]>2.2*W: s=2.2*W/a.shape[1]; a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    return a.astype(f32)/255
class Clip:                                      # a moving picture, read in order; between two of its frames the movement is filled in
    def __init__(s,f,crop=None,still=False): s.f,s.crop,s.c,s.n,s.fl,s.still=f,crop,None,-9,None,still
    def read(s):
        ok,a=s.c.read(); s.n+=1
        if ok and s.crop: h,w=a.shape[:2]; x0,y0,x1,y1=s.crop; a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
        if ok: s.a,s.b,s.fl=getattr(s,'b',a),a,None
    def at(s,t):
        if s.c is None: s.c=cv2.VideoCapture(s.f); s.r=s.c.get(5) or 30
        q=t*s.r; n=int(q); w=q-n
        if s.n<0 or n+1<s.n or n>s.n+40: s.c.set(cv2.CAP_PROP_POS_FRAMES,n); s.n=n-1
        while s.n<n+1: s.read()
        if w<.02 or s.still: return s.a.astype(f32)/255
        if s.fl is None:
            g=[cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) for x in (s.a,s.b)]; s.fl=cv2.resize(cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g[0],g[1],None),(s.a.shape[1],s.a.shape[0]))*2
        h,W_=s.a.shape[:2]; X,Y=np.meshgrid(np.arange(W_,dtype=f32),np.arange(h,dtype=f32)); f=s.fl; A=cv2.remap(s.a,X-w*f[...,0],Y-w*f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); B=cv2.remap(s.b,X+(1-w)*f[...,0],Y+(1-w)*f[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return (A.astype(f32)*(1-w)+B.astype(f32)*w)/255
SKY=Clip('src/ar/sky.webm',still=True); ROAD=Clip('../fest/in/drive/top/oldfest.mp4',(0,.11,1,.885)); COLL=Clip('../fest/clips/drone.mp4')
def level(a,lo,hi,g=1.0): return np.clip((lum(a) if a.ndim==3 else a)*1.0-lo,0,hi-lo)**g/(hi-lo)**g
def sway(t,k=1): return .0018*k*np.sin(t*1.7)+.001*k*np.sin(t*3.1+1),.0016*k*np.sin(t*1.3+2)
def inside(o,l,a,S,shade=.55,lift=.9): return mix(o,S*(lift-shade+2*shade*l)[...,None],a)             # a figure filled with a landscape
def veil(o,S,m,k=1.0): return mix(o,S,np.clip(m,0,1)*k)
def melt(t,y0,y1,seed=40): return ss(y0,y1,V+.16*(drift(noise(seed,7),.02*t,.01*t)-.5))               # where a figure turns into the land below
WARM=(rgb(28,31,28),rgb(128,130,114),rgb(238,238,220)); COOL=(rgb(18,30,38),rgb(104,126,132),rgb(228,238,236)); NIGHT=(rgb(6,10,17),rgb(56,84,98),rgb(214,226,226)); RUST=(rgb(16,8,9),rgb(126,70,52),rgb(246,214,184)); SKIN=(rgb(22,24,24),rgb(132,124,110),rgb(242,236,220)); SKINC=(rgb(14,22,28),rgb(112,122,122),rgb(232,236,232)); SKINR=(rgb(14,9,11),rgb(138,98,80),rgb(248,226,202))
def drone(o,x,y,s,t,ang=0,col=INK,soft=1.0,k=.92): # a small flying machine: flat body, two arms each side, turning rotors, landing legs
    K=4; n=int(s*W*K); m=np.zeros((n,n),f32); c=n/2; P=lambda a,b:(int(c+a*n/2),int(c+b*n/2)); T=lambda q:max(1,int(n*q)); box=lambda a,b,d,e,v=1:cv2.rectangle(m,P(a,b),P(d,e),v,-1,cv2.LINE_AA)
    cv2.fillConvexPoly(m,np.array([P(-.24,-.02),P(-.15,-.10),P(.15,-.10),P(.24,-.02),P(.16,.07),P(-.16,.07)],np.int32),1,cv2.LINE_AA); cv2.circle(m,P(0,.145),T(.036),1,-1,cv2.LINE_AA); box(-.03,.05,.03,.12)
    for q in (-1,1):
        for d,h,w in ((.70,-.05,.25),(.47,-.13,.19)):
            cv2.line(m,P(q*.16,-.03),P(q*d,h+.03),1,T(.020),cv2.LINE_AA); box(q*d-.030,h-.075,q*d+.030,h+.045); v=w*(.35+.65*abs(np.cos(t*53+d*9+q))); cv2.line(m,P(q*d-v,h-.085),P(q*d+v,h-.085),.85,T(.009),cv2.LINE_AA); cv2.ellipse(m,P(q*d,h-.085),(T(w/2),T(.010)),0,0,360,.30,-1,cv2.LINE_AA)
        cv2.line(m,P(q*.13,.05),P(q*.22,.26),1,T(.014),cv2.LINE_AA); cv2.line(m,P(q*.14,.26),P(q*.32,.26),1,T(.016),cv2.LINE_AA)
    M=cv2.getRotationMatrix2D((c,c),ang,1/K); M[0,2]+=x*W-c; M[1,2]+=y*H-c; m=blur(cv2.warpAffine(cv2.GaussianBlur(m,(0,0),K*.5),M,(W,H),flags=cv2.INTER_LINEAR),soft); return mix(o,np.broadcast_to(col,o.shape),m*k)
# ---------------------------------------------------------------- the opening and the jury
@functools.lru_cache(1)
def mark():                                      # the H of Hackfest: its own logo
    a=cv2.imread('../v3/chart/art/logo_hack.png').astype(f32)/255; return a
def opening(t):
    n=drift(noise(3,4),.02*t,.01*t); o=mix(rgb(236,243,248),rgb(188,209,224),np.clip(ss(.1,.95,np.hypot(U-.5,(V-.48)*.8)*1.35)*.8+.35*(n-.5),0,1)); show=ss(.05,.7,t); z=1+.012*t; S,T=72,.18; A,B='CMR','ACKFEST 4.0'; hh=S*1.62; lw=hh*1.07/1920; gap=.0125; w1,w2=width(A,'m',S,T),width(B,'m',S,T); w=w1+gap*1.9+lw+gap+w2; x=.5-w/2*z; y=.5+S/2160*z
    o=write(o,[(A,'m',S,T,0)],x,y,rgb(34,48,62),show,zoom=z); o=write(o,[(B,'m',S,T,0)],x+(w1+gap*2.9+lw)*z,y,rgb(34,48,62),show,zoom=z)
    a=mark(); k=(lw*z*W)/a.shape[1]; g=cv2.GaussianBlur(a,(0,0),max(.3,.38/k)); m=np.array([[k,0,(x+(w1+gap*1.9)*z)*W],[0,k,y*H-S*Q*z/2-k*a.shape[0]/2]],f32); c=cv2.warpAffine(g,m,(W,H),flags=cv2.INTER_LINEAR,borderValue=(1,1,1)); return o*(1-show*(1-c))
def jury(t):
    a=pic('orr2',(0,.0,1,1)); s=sway(t); S=fit(a,.55+.006*t,.50,1.9+.03*t,0,.5+s[0],.60); l=level(S,.05,.82,.9); sky=ss(.60,.18,V); base=grade(l,*WARM)*(.55+.45*ss(1.0,.55,V))[...,None]; o=mix(base,paper(t,CREAM),sky*.93)
    m=np.zeros((H,W),f32); d=np.zeros((H,W),f32)
    for q,i in enumerate((8,4,2,6,1,5,3,9,7)):        # the nine, as large as hills, in the mist behind the city
        L,A=stand(i,.115+.0965*q+.004*t*(q-4)/4,.445+.012*((q*5)%3-1)-.006*t,.150); m=m*(1-A)+A*(.80+.20*L); d=np.maximum(d,A)
    d=d*ss(.80,.60,V); o=mix(o,o*.45+grade(m*.55+.10,*WARM)*.35,d*.72); n=drift(noise(50,4),.03*t,0); o=mix(o,paper(t,CREAM),ss(.35,.9,n)*.55*ss(.28,.62,V)*ss(.86,.60,V))
    a=level(S,.05,.82,.9); o=mix(o,base,ss(.585,.68,V+.0*a)*.9)
    o=write(o,[('NINE TRACKS   ·   191 TEAMS','t',15,.26,0)],.5,.135,INK,ss(.10,.5,t),'c'); return write(o,[('THE JURY','m',50,.26,80)],.5,.135,INK,ss(.15,.65,t),'c')
# ---------------------------------------------------------------- the nine: a = the figure as a landscape, b = the face, clear
def a1(t): S=fit(pic('orr2'),.34+.008*t,.52,2.5,0,.62,.60); o=paper(t,CREAM); l,a=stand(1,.68,.40,.60+.02*t); G=grade(level(S,.05,.80),*WARM); a=np.maximum(a,ss(.60,.86,V+.10*(drift(noise(41,6),.02*t,0)-.5))*ss(.16,.52,U)*.96); return inside(o,np.where(a>.02,l,.5)*.8+.12,a,G,.34,1.06)
def b1(t): S=fit(pic('orr2'),.40+.006*t,.56,2.3,0,.62,.84); o=paper(t,CREAM); G=grade(level(S,.05,.80),*WARM); l,a=stand(1,.69-.003*t,.42,.56+.012*t); o=veil(o,G,ss(.74,.92,V)*ss(.05,.5,U),.85); return mix(o,veil(grade(l**1.05,*SKIN),G,melt(t,.66,.84)),a)
def a2(t): S=fit(pic('sky1',(0,.02,1,1)),.24+.012*t,.42,1.55+.02*t,0,.34,.58); o=paper(t,MIST); l,a=stand(2,.33,.33,.40+.014*t); return inside(o,l,a,grade(level(S,.08,.82),*WARM),.30,1.04)
def b2(t): S=fit(pic('sky1',(0,.02,1,1)),.55+.008*t,.45,1.25,0,.5,.86); G=grade(level(S,.08,.85),*WARM); o=paper(t,MIST); o=veil(o,G,ss(.66,1.0,V)*ss(.75,.2,U),.75); l,a=stand(2,.30+.003*t,.41,.52+.012*t); return mix(o,veil(grade(l,*SKIN),G,melt(t,.80,1.02)),a)
def a3(t): S=fit(SKY.at(2+t*6),.5,.5,1.25,0); G=grade(level(S,.22,.92),*COOL); o=paper(t,ICE); l,a=stand(3,.69,.47,.74+.02*t); o=inside(o,l,a,G,.34,.98); return drone(o,.40+.05*t,.20-.012*t,.17,t,5,rgb(24,38,46),.8)
def b3(t): S=fit(SKY.at(6+t*6),.5,.5,1.1,0); G=grade(level(S,.22,.92),*COOL); o=mix(paper(t,ICE),G,.20*ss(.8,.1,V)[...,None]*np.ones(3,f32)); o=drone(o,.47-.02*t,.16+.008*t,.115,t,-4,rgb(30,44,52),1.3,.85); l,a=stand(3,.72-.003*t,.43,.60+.012*t); return mix(o,veil(grade(l,*SKINC),G,melt(t,.86,1.04)),a)
def a4(t): S=fit(ROAD.at(4.10+t*.80),.5,.5,1.30+.03*t,-14); G=grade(level(S,.10,.95,1.2),*COOL); l,a=stand(4,.27,.50,.72+.02*t,-7); o=mix(G*.92,paper(t,CREAM)*(.86+.16*l)[...,None],a*.93); return veil(o,paper(t,CREAM),ss(.40,.60,U+.10*(drift(noise(44,6),.02*t,0)-.5)),.97)
def b4(t): S=fit(ROAD.at(5.95+t*.50),.5,.55,1.1,0,.40,.84); G=grade(level(S,.10,.95,1.1),*COOL); o=paper(t,CREAM); o=veil(o,G,ss(.70,1.0,V)*ss(.72,.25,U),.8); l,a=stand(4,.30+.003*t,.41,.54+.012*t); o=mix(o,veil(grade(l,*SKINC),G,melt(t,.76,1.0)),a); return drone(o,.56+.02*t,.15+.004*t,.10,t,5,rgb(40,52,56),1.3,.8)
def a5(t): S=fit(pic('pcb'),.46+.012*t,.50,1.55+.04*t,-22); G=grade(level(S,.05,.80),*COOL); l,a=stand(5,.72,.50,.70+.02*t,8); o=mix(G*.9,paper(t,ICE)*(.84+.18*l)[...,None],a*.94); return veil(o,paper(t,ICE),ss(.57,.35,U+.10*(drift(noise(45,6),.02*t,0)-.5)),.97)
def b5(t): S=fit(pic('pcb'),.5+.006*t,.5,1.3,-8); G=grade(level(S,.05,.80),*COOL); o=paper(t,ICE); l,a=stand(5,.71-.003*t,.42,.56+.012*t); return mix(o,veil(grade(l,*SKINC),screen(G*.85,grade(l,*SKINC)*.25),melt(t,.72,.92)),a)
def a6(t): S=fit(pic('rack'),.5,.47,1.05+.06*t,0,.30,.36); G=grade(level(S,.02,.75,.8)*ss(.56,.36,V),*NIGHT); o=dark(t,rgb(40,62,74)); l,a=stand(6,.30,.47,.78+.02*t); return mix(o,screen(G*(.45+.75*l)[...,None],grade(l,rgb(0,0,0),rgb(38,56,66),rgb(126,150,156))),a)
def b6(t): S=fit(pic('rack'),.5,.47,.95+.02*t,0,.29,.62); G=grade(level(S,.05,.9,1.2),*NIGHT); o=dark(t,rgb(38,58,70)); o=screen(o,G*(.34*ss(.60,.10,U)*ss(.22,.40,V))[...,None]); l,a=stand(6,.29+.003*t,.43,.58+.012*t); return mix(o,veil(grade(l,*SKINC),G*.45,melt(t,.86,1.06)),a)
def a7(t): S=fit(SKY.at(30+t*2.5),.5,.5,1.5,180); G=grade(np.clip((level(S,.0,1)-.26)*1.9,0,1),rgb(12,26,40),rgb(74,112,134),rgb(236,242,240)); o=paper(t,rgb(196,212,216)); l,a=stand(7,.70,.45,.66+.02*t); return inside(o,l,a,G,.30,1.02)
def b7(t): S=fit(SKY.at(18+t*7),.5,.5,1.2,180); G=grade(level(S,.20,.95,1.5),*NIGHT); o=mix(dark(t,rgb(48,72,86)),G,ss(.95,.1,V)[...,None]*.62); l,a=stand(7,.71-.003*t,.43,.55+.012*t); return mix(o,veil(grade(l,*SKINC),G*.75,melt(t,.80,1.0)),a)
def loop(t,x,y,s,w,part=1.0):                    # a line of light that runs in an endless loop
    n=400; p=np.linspace(0,1,n)*2*np.pi; d=1+np.sin(p)**2; X=x*W+s*W*np.cos(p)/d; Y=y*H+s*W*1.05*np.sin(p)*np.cos(p)/d; m=np.zeros((H,W),f32); k=int(n*part); q=(np.stack([X,Y],1)*16).astype(np.int32); cv2.polylines(m,[q[:max(2,k)]],False,1,max(1,int(w*Q)),cv2.LINE_AA,4); h=int((t*.45%1)*n); g=np.zeros_like(m); cv2.polylines(g,[np.take(q,range(h,h+46),0,mode='wrap')],False,1,max(1,int(w*1.5*Q)),cv2.LINE_AA,4); m=np.clip(m+g,0,1); c=blur(m,1.0); return c[...,None]*rgb(255,214,196)+(blur(m,7)*1.5)[...,None]*rgb(236,62,48)+(blur(m,34)*2.6)[...,None]*rgb(170,24,30)
def a8(t): o=paper(t,rgb(228,214,206)); o=o*mix(np.ones(3,f32),rgb(255,214,200),ss(.9,.2,np.hypot(U-.3,V-.5))[...,None]); l,a=stand(8,.30,.40,.66+.02*t); G=grade(l*.34,*RUST); o=mix(o,G,a); return screen(o,loop(t,.30,.80,.145,5,ss(-.2,1.3,t))*.95)
def b8(t): o=dark(t,rgb(60,34,38)); o=screen(o,loop(t,.30,.36,.215,4)*.60); l,a=stand(8,.30+.003*t,.42,.57+.012*t); P=grade(l,*SKINR); P=P*(1-.5*melt(t,.80,1.05))[...,None]; return mix(o,P,a)
def a9(t): S=fit(pic('marsb'),.60+.006*t,.5,2.75+.04*t,0,.5,.80); G=grade(level(S,.06,.88),*RUST)*ss(.68,.84,V)[...,None]; l,a=stand(9,.69,.41,.56+.02*t); o=mix(dark(t,rgb(46,24,22)),G,ss(.45,.95,V)[...,None]*.45); return mix(o,screen(G*(.25+.75*l)[...,None],grade(l,rgb(10,5,6),rgb(84,46,38),rgb(184,132,104))*(1-.72*ss(.68,.86,V))[...,None]),a)
def b9(t): S=fit(pic('marsb'),.46+.008*t,.5,1.55,0,.5,.79); G=grade(level(S,.06,.88,1.2),*RUST); o=dark(t,rgb(54,26,22)); o=veil(o,G*.75,ss(.62,.95,V)*ss(.2,.7,U),.85); l,a=stand(9,.71-.003*t,.42,.54+.012*t); o=mix(o,veil(grade(l,*SKINR),G*.8,melt(t,.80,1.0)),a); return o+embers(t,26,8,1.05,.55)*(1-a*.9)[...,None]
# ---------------------------------------------------------------- the end
def title(t):
    o=dark(t,rgb(26,12,10))*.6; k=ss(0,.9,t); s=blur(np.exp(-((V-.505)/.0016)**2)*ss(.62*k+.02,.0,np.abs(U-.5)),.6); line_=s[...,None]*rgb(255,150,80)*1.1+blur(s,26)[...,None]*rgb(220,60,20)*3.0; f=fire(t+3,.64,.34,23,1.2); m=np.zeros((H,W,3),f32); m=write(m,[('8 & 9 JANUARY 2027','m',62,.22,0)],.5,.505+31/1080,np.ones(3,f32),1,'c',1+.010*t)[...,0]; r=ss(.35,1.5,t+.5*(drift(noise(60,9),0,.05*t)-.5)); g=np.clip(f*1.15+rgb(196,58,18)*.92,0,1); g=g*(.72+.5*np.exp(-((V-.505)/.03)**2))[...,None]; o=screen(o,line_*(.35+.65*np.exp(-t*.5))); o=screen(o,f*(.30*np.exp(-((V-.53)/.05)**2)*ss(.5,.1,np.abs(U-.5)))[...,None]); o=mix(o,g,m*r); return screen(screen(o,blur(m*r,16)[...,None]*rgb(190,46,14)*.55),embers(t,60,6,1.0,.9))
def close(t):
    S=fit(COLL.at(.15+t*.72),.5,.5,1.03+.008*t); l=level(S,.03,.98); o=grade(l*.92+.05,*WARM); o=mix(o,S*.9,.16); o=mix(o,paper(t,MIST),(ss(.42,.02,V)*.94)[...,None]); o=mix(o,o*.72,ss(.7,1,V)[...,None]); o=write(o,[('CENTRE FOR ENGINEERING EDUCATION RESEARCH','t',13.5,.24,0)],.5,.10,INK,ss(.15,.6,t),'c'); o=write(o,[('CMR COLLEGE OF ENGINEERING & TECHNOLOGY','m',27,.17,58)],.5,.10,INK,ss(.3,.8,t),'c'); return o*(1-ss(3.15,3.95,t))
SIDE={1:(.085,.33),2:(.565,.36),3:(.085,.34),4:(.565,.36),5:(.085,.36),6:(.565,.36),7:(.085,.36),8:(.565,.36),9:(.085,.33)}
def frame(n):
    t=n/FPS
    if t<4: o=opening(t); return finish(o,n,.20)
    if t<6: return finish(jury(t-4),n)
    if t<51:
        i=int((t-6)//5)+1; u=t-6-5*(i-1); o=globals()[f"{'a' if u<2 else 'b'}{i}"](u if u<2 else u-2); o=np.clip(o,0,1).astype(f32); lightcol=PALE if (i in(6,9) or (i in(7,8) and u>=2)) else INK; return finish(card(o,i,u,*SIDE[i],lightcol,u>=2),n,.34 if i<6 else .42,i)
    if t<55: return finish(title(t-51),n,.42)
    return finish(close(t-55).astype(f32),n,.30)
if __name__=='__main__':
    out,ns=sys.argv[1],sys.argv[2:]; os.makedirs(out,exist_ok=True)
    for s in ns:
        r=range(*[int(x) for x in s.split(':')]) if ':' in s else [round(float(s)*FPS)]
        for n in r: cv2.imwrite(f'{out}/{n:05d}.png',frame(n),[cv2.IMWRITE_PNG_COMPRESSION,1])
