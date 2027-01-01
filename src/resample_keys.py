"""Build a playable bank of short, isolated instrumental attacks from the local recording.
Piano masks are restricted to a single pitch and its stretched natural partials.
Velocity, timing, voicing and note release are controlled entirely by score.json.
"""
from audition import *
from functools import lru_cache
def rms(x):return np.sqrt(np.mean(x**2)+1.e-10)
def hpf(x,f,order=2):
    return signal.sosfilt(signal.butter(order,f,fs=fs,btype='highpass',output='sos'),x,axis=0).astype('f')
def gain_around(t,knots):return np.interp(t,*zip(*knots))
def stretch(p):return np.interp(p,[36,46,60,72,81,89,94,98,101],[0,-.015,-.02,.01,.06,.096,.119,.16,.23])
def isolated(p,es,stem):
    # Reject other simultaneous pitches and their strong overtones where possible.
    es=[e for e in es if e.p==p and e.part in ('lead','right','left') and e.d>.05]
    if not es:return None
    start=round(.017*fs);n=round(.55*fs)
    ts=np.array([e.t for e in es]);k=np.round(ts*fs).astype(int)
    y=np.stack([stem[i-start:i+n] for i in k]) # W, T, 2
    s=y[:,start:start+round(.073*fs)]
    freq=hz(p+stretch(p));ns=s.shape[1]
    nf=16384
    f=fft.rfftfreq(nf,1/fs)
    S=fft.rfft(s*np.hanning(ns)[None,:,None],nf,axis=1,workers=3)
    A=np.mean(abs(S)**2,axis=2)
    a=A[:,np.abs(f-freq)<17].sum(1)**.5
    ratio=a/(A.sum(1)**.5+.01)
    score=ratio**.88*a**.65*np.array([1 if e.part=='lead' else .79 for e in es])
    subset=order(score,min(len(es),32))
    yi=y[subset];A=A[subset];ss=score[subset]
    rootfreq=(A[:,abs(f-freq)<max(17,freq*.012)].sum(1)**.5)
    # Align natural attacks to sub-millisecond accuracy before combining repeats.
    length=round(.068*fs)
    band=np.arange(start+110,start+110+length)
    ref=yi[0,band].reshape(-1)
    ref=ref/np.linalg.norm(ref)
    mats=[];corr=[]
    for v in yi:
        opts=np.stack([v[band[0]+d:band[-1]+1+d].reshape(-1) for d in range(-10,11)])
        options=opts@ref/np.linalg.norm(opts,axis=1).clip(1e-6)
        lag=np.argmax(options)-10
        mats.append(np.roll(v,-lag,axis=0))
        corr.append(options.max())
    weights=(ss/np.maximum(ss.max(),1e-6))**1.7*np.clip(corr,0,1)**1.85
    weights[0]=min(1,max(.55,float(weights[1:].sum())*.14))
    av=np.average(mats,weights=weights,axis=0).astype('f')
    # Project the composite stereo strike onto harmonics. The window is narrow
    # on sustained notes and slightly wider around short, high-register attacks.
    m=4096 if p<78 else 2048
    hop=m//16
    fq,tm,sp=signal.stft(av.T,fs,nperseg=m,noverlap=m-hop,nfft=m*2)
    mask=0.
    for h in range(1,17):
        if h*freq>15500:break
        expected=h*freq*(1+np.clip(0.00014*2**((p-60)/8),.000035,.004)*.5*(h*h-1))
        tol=max(fs/m*1.38,expected*(.004 if h==1 else .008))
        near=np.exp(-.5*((fq-expected)/tol)**2)
        if h>7:near*=np.exp(-.105*(h-7))
        mask=np.maximum(mask,near)
    # A narrow broadband hammer transient remains for the first 18 ms.
    early=np.clip(1-(tm-.018)/.023,0,1)
    mx=np.maximum(mask[:,None],.17*early[None,:]*np.clip((fq[:,None]-freq)/2300,0,1))
    _,wv=signal.istft(sp*mx[None],fs,nperseg=m,noverlap=m-hop,nfft=m*2)
    x=wv.T[start:start+n]
    amp=rms(x[:3300])
    if amp<.004:return None
    time=np.arange(len(x))/fs
    # Suppress bleed from later onsets and limit sample tails to a natural decay.
    env=np.sqrt(nd.uniform_filter1d((x**2).mean(1),round(.038*fs)).clip(1.e-10))
    target=amp*1.28*np.exp(-np.maximum(0,time-.037)*(3.8+.135*max(0,p-70)))
    scale=np.minimum(1.,target/(env+1.e-6))
    x*=nd.gaussian_filter1d(scale[::44],4).repeat(44)[:len(x),None]
    x*=np.minimum(1.,time[:,None]*1450)*np.minimum(1.,(time[-1]-time[:,None])*13)
    x=hpf(x,66 if p<60 else 130)
    return (x/rms(x[:4000])).astype('f'),es[subset[0]].t,ratio[subset[0]],freq
def createbank(es):
    piano=read('piano')
    evidence=[];bank={}
    for p in range(38,102):
        result=isolated(p,es,piano)
        if result is None:continue
        sig,src,ratio,freq=result
        evidence.append((p,key(p),round(src,5),round(ratio,4),round(freq,1)))
        bank['p%d'%p]=sig
    np.savez(w/'keybank.npz',**bank)
    with (w/'keybank.csv').open('w',newline='') as f:csv.writer(f).writerows(evidence)
    print('Keys',len(bank),[e[:2] for e in evidence if e[3]<.15])
def samplekit(data):
    stem=read('drums')
    def clip(t,d):
        j=round(t*fs)
        return np.array(stem[j:j+round(d*fs)])
    kit={}
    for k in (0,4):
        kicks=[e for e in data if e.p==36 and e.part=='kick' and e.b in range(20,34) and e.u%8==k and e.v>=112 and (e.b-19)%4!=0]
        a=np.stack([clip(e.t,.184) for e in kicks])
        wv=np.mean(a,axis=0)
        v=clip(kicks[np.argmax(np.sum(wv[None]*a,axis=(1,2)))].t,.184)
        wv+=hpf(v-wv,3100)*.68
        kit[36 if k==0 else 35]=wv
    for num,dur,cut in [(46,.151,2200),(42,.069,3900),(38,.112,280),(37,.078,440),(45,.086,143),(49,1.24,3500)]:
        cand=[e for e in data if e.p==num and e.part in PARTS[5:] and
              (e.b in range(19,33) if num in [46,42,38,37] else e.b==18 if num==45 else e.b in [1,9,19,51,71,87,138])]
        ys=np.stack([hpf(clip(e.t,dur),cut,4) for e in cand])
        r=np.sqrt(np.mean(ys[:,:2205]**2,axis=(1,2)))
        j=np.argsort(r)[round((len(cand)-1)*.76)]
        if num==49:
            # Prefer an unaccompanied downbeat without subsequent hats.
            j=next((ii for ii,e in enumerate(cand) if e.b==51),0)
        kit[num]=ys[j]
    for num,x in kit.items():
        t=np.arange(len(x))/fs
        x*=np.minimum(1,t*1800)[:,None]*np.minimum(1,(t[-1]-t)*min(110,6/t[-1]))[:,None]
        if num==49:x*=np.exp(-t*1.14)[:,None]
        if num==45:x*=np.exp(-np.maximum(t-.034,0)*48)[:,None]
        kit[num]=(x/rms(x[:min(len(x),4400)])).astype('f')
    np.savez(w/'drumbank.npz',**{'k%d'%n:x for n,x in kit.items()})
if __name__=='__main__':
    data=read_notes();createbank(data);samplekit(data)
