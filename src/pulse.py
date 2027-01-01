from pathlib import Path
import numpy as np
from scipy import signal,fft,ndimage as nd
import os
root=Path(os.getenv('SONG',Path(__file__).resolve().parents[1]))
w=root/'_work'
lab=Path(os.getenv('MUSICLAB',w))
D=root/'交付'
fs=44100
au=np.memmap(w/'original.f32','<f',mode='r').reshape(-1,2)
duration=len(au)/fs
def nm(n):return 'C C# D D# E F F# G G# A A# B'.split()[n%12]+str(n//12-1)
def hz(m):return 440*2.**((m-69)/12)
def midi(f):return 69+12*np.log2(f/440)
def order(x,n):return np.argsort(x)[-n:][::-1]
def get_flux(a=au):
    x=a.mean(axis=1)
    n=2048;hop=147
    win=np.hanning(n).astype(np.float32)
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,n//2), n)[::hop]
    bins=np.searchsorted(np.fft.rfftfreq(n,1/fs),[0,120,350,1100,3500,7500,15500,20200])
    flux=np.zeros((len(frames),len(bins)-1));mag=flux.copy();last=None
    for i in range(0,len(frames),1024):
        s=np.abs(fft.rfft(frames[i:i+1024]*win,workers=4))
        if last is None:last=s[:3]*0
        diff=(np.log1p(s)-np.log1p(np.vstack([last,s[:-3]]))).clip(0)
        last=s[-3:]
        flux[i:i+len(s)]=np.add.reduceat(diff,bins[:-1],axis=1)
        mag[i:i+len(s)]=np.add.reduceat(s**2,bins[:-1],axis=1)**.5
    return flux,mag
def periodicity(v,limit=6):
    f=np.arange(0,31000)/10
    power=np.abs(fft.rfft(v-np.mean(v),n=180000)[:len(f)])
    p=signal.find_peaks(power,distance=20)[0]
    ii=p[f[p]>40]; jj=ii[order(power[ii],limit)]
    return ' '.join('%.1f/%d'%(f[i],round(power[i]/len(v)*10000)) for i in jj)
def analyze():
    flux,mag=get_flux()
    np.savez(w/'flux.npz',f=flux,m=mag)
    a=flux/np.quantile(flux,.95,axis=0)
    va=a[:,0:6].mean(1)
    for v in [va,*a[:,:6].T,mag[:,0]/100]:
        print(periodicity(v,10))
    for i in range(0,255,10):
        seg=slice(i*300,i*300+3000)
        print('%3d'%i, '%6.2f'%(np.mean(au[fs*i:fs*(i+10)]**2)**.5*100),mag[seg].mean(0).astype(int),periodicity(va[seg],5))
    p=signal.find_peaks(va[:300*30],height=.7,distance=14)[0]
    print('onset',[(round(i/300,3),round(va[i],1)) for i in p[:80]])
if __name__=='__main__':analyze()
