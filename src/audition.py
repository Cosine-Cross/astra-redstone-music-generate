"""Render the transcription on the machine's existing General MIDI instruments.
No music search, backing record, or separated song is mixed into this render."""
from midiout import *
import struct
import functools
import soundfile as sf
def chunks(a):
    i=0
    while i<len(a)-7:
        c,n=struct.unpack_from('<4sI',a,i)
        yield c,a[i+8:i+8+n]
        i+=8+n+(n%2)
def sub(a,name):
    return next(k[4:] for c,k in chunks(a) if c==b'LIST' and k[:4]==name)
@functools.lru_cache()
def loadgm():
    import os
    a=(Path(os.environ.get('SystemRoot','C:/Windows'))/'System32/drivers/gm.dls').read_bytes()[12:]
    instr={};waves=[]
    for ty,wave in chunks(sub(a,b'wvpl')):
        fields=dict(chunks(wave[4:]))
        sr=struct.unpack_from('<I',fields[b'fmt '],4)[0]
        data=np.frombuffer(fields[b'data'],dtype='<i2').astype('f')/32768
        waves.append([data,sr])
    for _,ins in chunks(sub(a,b'lins')):
        head=dict(chunks(ins[4:]))[b'insh']
        _,bank,program=struct.unpack('<III',head)
        if bank not in [0,0x80000000] or program not in [0,1,2,33,34,36]:continue
        regions=[]
        for _,a in chunks(sub(ins[4:],b'lrgn')):
            f=dict(chunks(a[4:]))
            lo,hi=struct.unpack_from('<HH',f[b'rgnh'])
            wavidx=struct.unpack_from('<I',f[b'wlnk'],8)[0]
            data,sr=waves[wavidx]
            base,fine,att,opts,lp=struct.unpack_from('<HhiII',f[b'wsmp'],4)
            st,length=(0,0) if not lp else struct.unpack_from('<II',f[b'wsmp'],28)
            regions.append((lo,hi,base,fine,st,length,data,sr))
        instr[bank,program]=regions
    return instr
@functools.lru_cache(maxsize=512)
def timbre(p,program,dur=4):
    drum=program<0
    seq=loadgm()[(0x80000000 if drum else 0),0 if drum else program]
    lo,hi,base,fine,st,l,dat,sr=next(e for e in seq if e[0]<=p<=e[1])
    ratio=2**((p-base+fine/100)/12)*sr/fs
    n=int(fs*dur)
    t=np.arange(n)/fs
    u=np.arange(n)*ratio
    if l and not drum:u=np.where(u<st+l-1,u,(u-st)%l+st)
    y=np.interp(u,np.arange(len(dat)),dat,right=0)
    y=signal.sosfilt(signal.butter(2,28,fs=fs,btype='highpass',output='sos'),y)
    if not drum:
        env=np.exp(-t*(.79+max(0,p-59)*.033)) if program<10 else np.exp(-t*1.17)
        y*=env
    rms=(np.mean(y[:round(fs*.1)]**2)+1.e-8)**.5
    return (y/rms).astype('f')
def note(e):
    part=e.part
    dur=e.d
    if part in ['kick','crash','snare','hat']:
        y=timbre(e.p,-1,3)[:int(fs*dict(kick=.26,snare=.23,hat=.13 if e.p==46 else .06,crash=1.43)[part])]
        t=np.arange(len(y))/fs
        if part=='kick':
            sub=.94*np.sin(2*np.pi*(51*t+3.85*(1-np.exp(-53*t))))*np.exp(-t*10.5)
            y=y*.53+sub
        return (y*np.minimum(1,(t[-1]-t)*80)).astype('f')
    if part=='bass':
        t=np.arange(round(fs*(dur+.081)))/fs
        y=timbre(e.p,33)[:len(t)]
        f=hz(e.p)
        b=np.sin(2*np.pi*f*t+.3)
        s=1.08*b+.60*np.sin(4*np.pi*f*t+.4)+.45*np.sin(6*np.pi*f*t+.7)
        y=.45*y+.61*s*np.minimum(t*150,1)*np.exp(-t*1.33)
        y*=np.exp(-np.maximum(0,t-dur)*48)
    elif part=='swell':
        ts=np.arange(round(fs*dur))/fs
        y=timbre(e.p,0)[:len(ts)][::-1]*(ts/dur)**2.2
    else:
        tail=.31 if part=='lead' else .208
        t=np.arange(round(fs*(dur+tail)))/fs
        y=timbre(e.p,0)[:len(t)]
        y=.86*y+.155*timbre(e.p,1)[:len(t)]
        y*=np.exp(-np.maximum(0,t-dur)*(15 if part=='lead' else 21.5))
        if e.b==170:y*=np.exp(-t*4)
    return y.astype('f')
gains=dict(lead=1.,right=.72,left=.64,bass=1.04,kick=1.53,hat=.29,snare=.5,crash=.38,swell=1.16)
def room(x,wet=.18):
    rng=np.random.default_rng(168)
    t=np.arange(round(fs*1.6))/fs
    res=x.copy()
    mid=x.mean(1)
    for k in [0,1]:
        ir=rng.standard_normal(t.size)
        ir=signal.sosfilt(signal.butter(2,[225,6700],fs=fs,btype='bandpass',output='sos'),ir)
        ir*=np.exp(-5.4*t)*(t>.021)
        ir/=np.linalg.norm(ir)
        ir[round(fs*(.034+k*.004))]+=.41
        ir[round(fs*(.076-k*.006))]+=.24
        res[:,k]+=wet*signal.oaconvolve(mid,ir.astype('f'))[:len(x)]
    return res
def master(x,db=-15):
    x=signal.sosfilt(signal.butter(2,28,fs=fs,btype='highpass',output='sos'),x,axis=0).astype('f')
    n=(len(x)//882)
    levels=np.mean((x[:n*882].reshape(n,-1)**2),axis=1)**.5
    a=nd.gaussian_filter1d(levels,5)
    gain=10**(db/20)/max(1.e-6,np.quantile(a,.77))
    sm=nd.gaussian_filter1d((np.clip(a*gain/.17,1.,6.))**(-.65),4)
    x*=gain
    x[:n*882]*=np.repeat(sm,882)[:,None]
    x=.96*np.tanh(x*1.15)
    return x.astype('f')
def render(data):
    lead=np.zeros_like(au,dtype='f',subok=False)
    piano=lead.copy();rhythm=lead.copy()
    for e in data:
        y=note(e)
        x=lead if e.part=='lead' else piano if e.part in ['left','right','swell'] else rhythm
        v=gains[e.part]*((e.v/100)**1.46)
        if e.p>90 and e.part=='lead':v*=.84
        pan=(e.p-74)*.006 if e.part=='lead' else .22 if e.part=='right' else -.23 if e.part=='left' else .17 if e.part=='hat' else 0
        st=round(fs*e.t)
        x[st:st+len(y),0]+=y*v*(1-pan)**.5
        x[st:st+len(y),1]+=y*v*(1+pan)**.5
    melody=room(lead,.215)
    full=melody+room(piano,.21)+rhythm
    for name,x,db in [('melody',melody,-16.4),('arrangement',full,-14.8)]:
        y=master(x,db)
        print(name,len(y)/fs,float((y**2).mean()**.5),float(abs(y).max()))
        sf.write(w/(name+'.wav'),y,fs,'PCM_24')
if __name__=='__main__':render(read_notes())
