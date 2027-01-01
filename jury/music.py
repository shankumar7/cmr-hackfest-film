"""The reference's own music, 32 beats (32 s) shorter, cut where a sung line has just ended."""
import numpy as np, scipy.io.wavfile as wf
sr,a=wf.read('ms.wav'); a=a.astype(float); m=a.mean(1); T0,T1,S=22.25-.06,54.25-.06,6.25; F=int(.045*sr); w=int(.4*sr); i=int(T0*sr); best=None
for d in range(-int(.03*sr),int(.03*sr),2):
    j=int(T1*sr)+d; g,q=m[i-w:i+w],m[j-w:j+w]; c=(g*q).sum()/np.sqrt((g*g).sum()*(q*q).sum()); best=max(best,(c,d)) if best else (c,d)
j=int(T1*sr)+best[1]; print('alike',round(best[0],2),'moved ms',round(best[1]/sr*1000,1)); x=np.linspace(0,1,2*F)[:,None]; fa,fb=np.cos(x*np.pi/2),np.sin(x*np.pi/2); n=np.sqrt(fa**2+fb**2+2*max(best[0],0)*fa*fb)
o=np.vstack([a[int(S*sr):i-F],(a[i-F:i+F]*fa+a[j-F:j+F]*fb)/n,a[j+F:]])[:int(59*sr)]; print(len(o)/sr,abs(o).max()); wf.write('short.wav',sr,o.astype(np.float32))
m=o.mean(1); N=2048;h=sr//100; X=np.log1p(30*np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(m,N)[::h]*np.hanning(N)))); d=np.abs(np.diff(X,axis=0)).mean(1); t=(np.arange(len(d))*h+N/2)/sr; e=[round(float(d[abs(t-k)<.12].max()),3) for k in range(1,55)]; print('change at each beat',np.mean(e).round(3),'most',max(e),'; at the join',e[15]); r=[round(float(20*np.log10(np.sqrt((m[k*sr:(k+1)*sr]**2).mean())+1e-6))) for k in range(59)]; print('loudness',r)
