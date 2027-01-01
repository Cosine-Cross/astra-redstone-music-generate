"""Shape the re-played score with slow per-band loudness curves from each original stem.
No time-domain reference waveforms are passed through these curves into the score render.
"""
from performance import *
def smooth_rms(x,dt):
    n=len(x)//441
    p=np.mean(x[:441*n].reshape(n,-1)**2,axis=1)
    return np.sqrt(nd.gaussian_filter1d(p,dt*100).clip(1.e-12))
def wide(x,amt):
    m=x.mean(1)
    return x*amt+(1-amt)*m[:,None]
def gain_curve(x,ref,dt=.27,floor=.012,amount=.83,cap=(.47,1.66)):
    actual=smooth_rms(x,dt)
    ideal=smooth_rms(ref,dt)
    g=((ideal+floor)/(actual+floor))**amount
    g=nd.gaussian_filter1d(g.clip(*cap),dt*48)
    l=np.arange(len(x))
    curve=np.interp(l,np.arange(len(g))*441+220,g).astype('f')
    return x*curve[:,None]
def split(x,c):
    out=signal.sosfilt(signal.butter(1,c,fs=fs,output='sos'),x,axis=0).astype('f')
    return out,x-out
def color(x,ref,cuts):
    mix=0
    for freq in cuts:
        lo,x=split(x,freq)
        r,ref=split(ref,freq)
        y=gain_curve(lo,r,.37,.012,.73)
        mix=mix+y
    return mix+gain_curve(x,ref,.34,.009,.72,cap=(.6,2.34))
def late(x):
    wet=np.zeros_like(x)
    mid=x.mean(1)
    rng=np.random.default_rng(5816)
    for i in range(2):
        t=np.arange(round(fs*4.78))/fs
        ir=rng.standard_normal(len(t))
        ir=signal.sosfilt(signal.butter(2,[180,7250],fs=fs,btype='bandpass',output='sos'),ir)
        ir*=np.exp(-1.84*t)*np.clip((t-.05)*20,0,1)
        ir/=np.linalg.norm(ir)
        ir[round((.215+i*.053)*fs)]+=.19
        wet[:,i]=signal.oaconvolve(mid,ir.astype('f'))[:len(x)]
    return wet
def air_riser(a,t0,t1,amt,up,seed):
    n=round((t1-t0)*fs); start=round(t0*fs)
    rng=np.random.default_rng(seed);u=np.arange(n)/n
    for c in range(2):
        y=rng.standard_normal(n)
        y=signal.sosfilt(signal.butter(2,[410,15900],fs=fs,btype='bandpass',output='sos'),y)
        tt=u if up else 1-u
        f=370*2**(4.46*tt)
        wv=np.sin(np.cumsum(2*np.pi*f/fs))
        x=(y*.83+wv*.11)*np.exp(-5*(1-tt))*np.clip(u*120,0,1)*np.clip((1-u)*90,0,1)
        a[start:start+n,c]+=x*amt
def finalmix():
    p,d,b=[sf.read(w/(k+'_mix.wav'),dtype='float32')[0] for k in ['piano','drum','bass']]
    p=wide(p,1.13)
    p=color(p,read('piano'),[243,2350])
    p+=.225*late(p)
    # Two swells of the resonance filter just before the quiet piano passages.
    p=gain_curve(p,read('piano'),.133,.005,.72,(.34,1.60))
    d=color(d,read('drums'),[360,4900])
    d=wide(d,1.12)
    b=color(b,read('bass'),[81,357])
    b=wide(b,.23)
    mix=p+d+b
    for j,(aa,bb,level) in enumerate([(1,5,.095),(5,9,.09),(17,19,.103),(33,35,.093),(49,51,.097),(67,71,.101),(85,87,.08),(102,104,.086),(119,121,.074),(136,138,.116),(152,154,.078),(168,170,.102)]):
        t=bt(aa)
        air_riser(mix,max(.32,t-2.11),t,level*.72,True,j)
        air_riser(mix,t,t+2.84,level*.48,False,j+1)
        if bb!=5:
            air_riser(mix,bt(bb)-1.36,bt(bb),level*.53,True,j+2)
            air_riser(mix,bt(bb),bt(bb)+2.01,level*.46,False,j+3)
    air_riser(mix,bt(170),bt(170)+3.2,.105,False,189)
    air_riser(mix,bt(121)+.64,bt(121)+2.66,.055,True,258)
    y=gain_curve(mix,au,.115,.02,.50,(.64,1.58))
    ref=read('piano')
    hybrid=p+(au-ref)
    for f,z,db in [('studio',y,-12.82),('keyswap',hybrid,-13.1),('reference',ref,-15.5)]:
        out=master(z,db)
        print(f,round(float(rms(out)),3),float(abs(out).max()))
        sf.write(w/(f+'.wav'),out,fs,'PCM_24')
if __name__=='__main__':finalmix()
