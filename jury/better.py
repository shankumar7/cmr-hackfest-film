"""Sharper portraits: a general picture enhancer (Real-ESRGAN), mixed with the plain enlargement. No face generator: nothing is invented, and the result made small again must equal the photo."""
import cv2,numpy as np,torch,sys; from spandrel import ModelLoader
torch.set_num_threads(4); M={}
def net(k):
    if k not in M: M[k]=ModelLoader().load_from_file(f'web/m/{k}.pth').model.eval()
    return M[k]
def up(a,k='gen4'):
    t=torch.from_numpy(a[...,::-1].copy()).permute(2,0,1)[None].float()/255
    with torch.no_grad(): o=net(k)(t)
    return (o[0].permute(1,2,0).clamp(0,1).numpy()[...,::-1]*255).astype(np.float32)
def enhance(a,mix=.72,size=4,k='gen4'):
    e=up(a,k); e=cv2.resize(e,(a.shape[1]*size,a.shape[0]*size),interpolation=cv2.INTER_AREA if e.shape[0]>a.shape[0]*size else cv2.INTER_CUBIC); p=cv2.resize(a.astype(np.float32),(e.shape[1],e.shape[0]),interpolation=cv2.INTER_LANCZOS4); o=e*mix+p*(1-mix)
    for _ in range(3): d=a-cv2.resize(o,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA); o+=cv2.resize(d,(o.shape[1],o.shape[0]),interpolation=cv2.INTER_CUBIC)*.8     # kept true to the photo
    d=np.abs(a-cv2.resize(o,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_AREA)).mean(); return np.clip(o,0,255).astype(np.uint8),d
if __name__=='__main__':
    v=[]
    for n,(f,x,y,w) in {'1d':('web/u/1d',230,20,340),'1b':('web/u/1b',70,0,230),'3a':('web/u/3a',100,20,130),'3card':('in/t3.png',260,330,220),'5card':('in/t5.png',270,380,200),'6card':('in/t6.png',230,330,250)}.items():
        a=cv2.imread(f)[y:y+w,x:x+w]; o,d=enhance(a,k=sys.argv[1]); print(n,'differs from the photo by',round(float(d),2),'of 255'); v+=[cv2.vconcat([cv2.resize(a,(480,480),interpolation=cv2.INTER_CUBIC),cv2.resize(o,(480,480),interpolation=cv2.INTER_AREA)])]
    cv2.imwrite('s1.png',cv2.hconcat(v))
