"""Render the existing six-part score using only note and drum slices from the user's file."""
from render4 import names,D,w,fs,stem,au,fft,signal,np,hz,save,json,E,encode,Counter
from functools import lru_cache
from pathlib import Path
import shutil
ticks=2848
parts=json.loads((w/'ensemble.json').read_text(encoding='utf8'))[0]
sources=[stem(s) for s in ('piano','other','guitar','bass','drums')]
stats=Counter()
@lru_cache(None)
def window(N):
    return np.hanning(N).astype('f')
@lru_cache(None)
def mask(n,N):
    f=fft.rfftfreq(N,1/fs)
    f0=hz(n)
    harmonic=np.clip(np.rint(f/f0),1,40)
    width=np.sqrt((.013*f)**2+(fs/N*1.28)**2)
    dist=abs(f-harmonic*f0)/np.minimum(.26*f0,width)
    return np.exp(-.5*dist**2).astype('f')
def isolate(clip,n):
    # Overlap-add a stereo harmonic filter. Keep the attack and individual partial phases.
    N=8192 if n<42 else 4096 if n<65 else 2048
    h=N//4
    win=window(N)
    x=np.pad(clip,((N//2,N),(0,0)))
    frames=np.lib.stride_tricks.sliding_window_view(x,N,axis=0)[::h]
    sp=fft.rfft(frames*win)
    sp*=mask(n,N)
    y=fft.irfft(sp)*win
    out=np.zeros_like(x)
    for j in range(4):
        block=y[j::4].transpose(0,2,1).reshape(-1,2)
        out[j*h:j*h+len(block)]+=block
    return out[N//2:N//2+len(clip)]/1.5
def sample_energy(x):
    a=x[:min(len(x),fs//6)]
    return float(np.mean(a*a)**.5)
def quality(s,n,start,length):
    if n<48:return 0.
    i=round(start*200)
    segment=E[s+1,i:i+max(6,min(28,round(length*200))),n-48]
    return float((segment[:,1]+.004*segment[:,0]).mean())
def source_for(k,n,t,dur):
    if k==4:return 3
    if k==2 or n<48:return 0
    bias=[[1.12,1,.97],[1,1.06,2.6],[1,0,0],[.15,2.3,.48]][k]
    return int(np.argmax([quality(s,n,t,dur)*bias[s] for s in range(3)]))
# Record useful alternate articulations at the same pitch. No translated or inferred notes.
bank={}
for k,track in enumerate(parts[:4]):
    for a,b,n,v,*_ in track:
        if n<48:continue
        t=a/ticks;dur=(b-a)/ticks
        for s in range(3):
            q=quality(s,n,t,dur)
            if q>.025:bank.setdefault((n,s),[]).append((t,dur,q))
def note(k,start,duration,n,vel):
    s=source_for(k,n,start,duration)
    release=[.068,.080,.100,.108,.043][k]
    d=duration+release*3.6
    def get(s,t):
        left=round((t-.009)*fs)
        x=sources[s][left:left+round((d+.009)*fs)]
        return isolate(x,n)[round(.009*fs):]
    x=get(s,start)
    power=sample_energy(x)
    if power<.018 and k!=4 and n>=48:
        # A weak or detached stem can be replaced with another actual strike of the same key.
        matches=[(min(.19,q)*(1 if s==src else .7)*min(1,span/max(.085,duration)),src,t)
            for src in range(3) for t,span,q in bank.get((n,src),[]) if abs(t-start)>.07 and span>=duration*.76]
        if matches:
            _,src,t=max(matches)
            alt=get(src,t)
            if sample_energy(alt)>power*1.55:
                x=alt;power=sample_energy(x);s=src;stats['reuse']+=1
    stats[s]+=1
    time=np.arange(len(x))/fs
    # Keep rapid runs articulate and longer natural attacks intact.
    envelope=(1-np.exp(-time/.0022))*np.exp(-np.maximum(time-duration,0)/release)
    # Avoid pumping quiet notes or magnifying separation noise.
    g=np.clip((.092/(power+.004))**.76,.26,3.4)
    return x*(envelope*g*(vel/86)**.77)[:,None]
def drum(start,n,v):
    # Separate the scored drum hits by time and frequency. No continuous backing track.
    span={36:.27,38:.19,42:.095,46:.24,49:.62}[n]
    t=round(start*fs)
    x=sources[4][t:t+round(span*fs)]
    f={36:220,38:[155,11500],42:6100,46:5100,49:3100}[n]
    sos=signal.butter(3,f,btype='lowpass' if n==36 else 'bandpass' if n==38 else 'highpass',fs=fs,output='sos')
    x=signal.sosfilt(sos,x,axis=0)
    time=np.arange(len(x))/fs
    env=(1-np.exp(-time/.00085))*np.exp(-np.maximum(0,time-span*.24)/(span*.26))
    gain=np.clip((.09/(sample_energy(x)+.002))**.5,.44,2.3)
    return x*(env*gain*(v/86)**.5*(1.17 if n==36 else 1))[:,None]
def room(x,wet):
    for seconds,level in ((.029,.22),(.049,.14),(.074,.105),(.102,.083),(.138,.067),(.189,.047),(.23,.024)):
        lag=int(fs*seconds)
        x[lag:]+=wet*level*x[:-lag,::-1]
def render():
    tracks=[]
    for k,events in enumerate(parts):
        x=np.zeros((len(au),2),'f')
        for a,b,n,v,*_ in events:
            start=a/ticks;idx=round(start*fs)
            y=drum(start,n,v) if k==5 else note(k,start,(b-a)/ticks,n,v)
            x[idx:idx+len(y)]+=y
        if k<4:room(x,[.44,.36,.46,.53][k])
        rms=np.sqrt((x[:180*fs].reshape(-1,fs//4,2)**2).mean((1,2)))
        x*=[.138,.077,.095,.096,.137,.123][k]/max(.002,np.quantile(rms,.89))
        # Broad bass shelf and presence dip matched to band powers of this source.
        for freq,amount in [(234,.29),(510,.14),(3600,-.135)]:
            low=signal.sosfiltfilt(signal.butter(2,freq,fs=fs,output='sos'),x,axis=0)
            x+=amount*low
        x[:]=.82*np.tanh(x/.82)
        print(k,len(events),round(float(np.max(abs(x))),3),flush=True)
        tracks.append(x)
    total=sum(tracks)
    # A shared stereo gain envelope limits peaks and keeps the sum of all six faders exact.
    from scipy.ndimage import maximum_filter1d,gaussian_filter1d
    peak=maximum_filter1d(np.max(abs(total),axis=1),size=2205)
    low=gaussian_filter1d(peak[::110],5)
    env=np.interp(np.arange(len(peak)),np.arange(len(low))*110,low)
    gain=(.93/np.maximum.reduce([np.full_like(peak,.88),env,peak]))[:,None]
    for label,x in zip(names,tracks):save(np.clip(x*gain,-.95,.95),label+'分轨')
    save(total*gain,'六声部合奏')
    save(tracks[0]*(.915/np.max(abs(tracks[0]))),'主旋律独奏')
    encode(np.column_stack([(au-stem('drums')-stem('bass')).mean(1)*.75,tracks[0].mean(1)*1.05]),'左原声右独奏')
    print(stats, 'RMS',round(float(np.mean((total*gain)**2)**.5),4))
if __name__=='__main__':
    for src,name in [('六声部合奏','合成音色合奏'),('主旋律独奏','合成音色独奏')]:
        if not (D/(name+'.mp3')).exists():shutil.copyfile(D/(src+'.mp3'),D/(name+'.mp3'))
    render()
