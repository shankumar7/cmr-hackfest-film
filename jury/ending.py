"""The end of the music: it goes out slowly while a large room takes it over and rings on under the logos."""
import numpy as np,scipy.io.wavfile as wf
from scipy.signal import fftconvolve,butter,sosfilt
sr,a=wf.read('short59.wav'); a=a.astype(float); n=63*sr; d=np.zeros((n,2)); d[:len(a)]=a[:n]; t=np.arange(n)/sr; ss=lambda p,q,x:(lambda u:u*u*(3-2*u))(np.clip((x-p)/(q-p),0,1))
r=np.random.default_rng(4); L=int(7*sr); q=np.arange(L)/sr; ir=r.normal(0,1,(L,2))
lo=sosfilt(butter(2,1400,fs=sr,output='sos'),ir,axis=0); hi=sosfilt(butter(2,[1400,6500],'band',fs=sr,output='sos'),ir,axis=0); ir=lo*np.exp(-q*6.9/7.5)[:,None]+.6*hi*np.exp(-q*6.9/4.0)[:,None]; ir*=np.clip(q/.03,0,1)[:,None]; ir/=np.sqrt((ir**2).sum(0))
send=d*(ss(54.5,57.5,t)*(1-ss(58.3,58.9,t)))[:,None]; send=sosfilt(butter(2,160,'high',fs=sr,output='sos'),send,axis=0); wet=np.stack([fftconvolve(send[:,c],ir[:,c])[:n] for c in (0,1)],1)
k=.40; o=d*(1-ss(56.6,58.95,t))[:,None]*ss(0,.05,t)[:,None]+wet*k*(1-ss(60.6,62.9,t))[:,None]; o*=min(1,.95/abs(o).max()); wf.write('short.wav',sr,o.astype(np.float32))
print('loudness by half second from 55:',[round(float(20*np.log10(np.sqrt((o[int(x*sr):int((x+.5)*sr)]**2).mean())+1e-6))) for x in np.arange(55,63,.5)],'peak',round(abs(o).max(),2)); print('first 54 s unchanged:',bool(abs(o[sr:54*sr]-d[sr:54*sr]).max()<1e-9))
