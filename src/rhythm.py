from lead import *
from spectral import ridges
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
import collections
BARMAX=171
def savebass():
    x=mono('bass');num=BARMAX*16
    t=bt(1,np.arange(num))
    o=np.load(w/'bp_bass.npz')
    f=o['fr'];v=o['on']
    bp=np.mean(f[np.rint((t[:,None]+np.linspace(.015,.071,5))*22050/256).astype(int)],axis=1)
    op=np.max(v[np.rint((t[:,None]+np.linspace(-.024,.026,6))*22050/256).astype(int)],axis=1)
    pcs=np.arange(24,57)
    width=round(.114*fs)
    z=frames(x,t,width/fs,-.010)
    ff=fft.rfftfreq(16384,1/fs)
    spec=np.abs(fft.rfft(z*np.hanning(width),16384,axis=1,workers=5)[:,:680])*4/width
    idx=hz(pcs)[:,None]*np.arange(1,9)/ff[1]
    ix=np.floor(idx).astype(int)
    a=spec[:,ix]*(ix+1-idx)+spec[:,ix+1]*(idx-ix)
    pwr=(spec**2).sum(1)**.5
    a=a/(pwr[:,None,None]+.01)
    # Favour a coherent harmonic family, allowing the fundamental to be weaker
    # than partials 2/3. Penalty for a competing odd-partial series one octave down.
    harm=(a**1.65)@np.array([1.20,1,.92,.8,.68,.56,.41,.35])
    h2=np.pad(harm,((0,0),(12,0)))[:,:len(pcs)]
    h3=np.pad(harm,((0,0),(0,12)))[:,12:]
    bpn=bp[:,pcs-21]
    score=harm+.40*bpn+.036*op[:,pcs-21]
    # envelope fluctuations at the sixteenth boundaries, including attacks of equal pitch
    rms=np.mean(frames(x,t,.085,.003)**2,axis=1)**.5
    resp=[]
    for hzlo,hzhi in [(25,150),(150,350),(350,1150),(1150,4200)]:
        y=signal.sosfilt(signal.butter(3,[hzlo,hzhi],fs=fs,btype='bandpass',output='sos'),x)
        resp.append(np.stack([np.mean(frames(y,t,.032,j)**2,axis=1)**.5 for j in [-.030,.004,.04]],axis=1))
    # viterbi with weak pitch-jump avoidance. Rests derived from bass stem.
    z=score.copy(); prev=np.zeros(z.shape,'i')
    d=abs(pcs[None,:]-pcs[:,None])
    for i in range(1,len(z)):
        cost=z[i-1][:,None]-(d!=0)*.042*(min(rms[i-1],rms[i],.1)*10)
        prev[i]=cost.argmax(0)
        z[i]+=cost.max(0)
    seq=[z[-1].argmax()]
    for i in reversed(range(1,len(z))):seq.append(prev[i,seq[-1]])
    p=pcs[np.array(seq[::-1])]
    np.savez(w/'bass_features.npz',t=t,bp=bpn,op=op[:,pcs-21],pcs=pcs,score=score,p=p,rms=rms,resp=resp)
def savedrums():
    x=mono('drums');num=BARMAX*32
    t=bt(1,np.arange(num)*.5)
    # Aligned transient templates from isolated attacks, normalized per band.
    bands=[(34,132),(132,349),(349,1200),(1200,4100),(4100,8000),(8000,16000)]
    resp=[];corrs=[];mag=[]
    for ib,(lo,hi) in enumerate(bands):
        y=signal.sosfilt(signal.butter(3,[lo,hi],fs=fs,btype='bandpass',output='sos'),x).astype('f')
        z1=frames(y,t,.039,.002)
        resp.append(np.stack([np.mean(frames(y,t,.021,j)**2,axis=1)**.5 for j in [-.022,.002,.022,.049]],axis=1))
        mag.append(np.mean(z1**2,axis=1)**.5)
        # Kick, backbeat, hat, closed hat reference rows
        k0=np.array([(b-1)*32+u*2 for b in [20,21,22,23,24,25,27,28,29,30,31,32,36,37,38,39,40,44,45] for u in [0,8]])
        refs=[]
        for ji in [0,4,2,1,3]:
            aa=z1[k0+ji*2]
            if ji==4:aa=aa-z1[k0]
            r=aa.mean(0)
            refs.append(r)
        shifts=range(-6,7)
        zz=frames(y,t,.039+12/fs,.002-6/fs)
        # absorb one-sample differences in the original mix
        dc=np.stack([zz[:,k:k+z1.shape[1]]@np.array(refs).T for k in range(0,13)],axis=0).max(axis=0)
        corrs.append(dc/z1.shape[1]/(np.mean(np.array(refs)**2,axis=1)**.5+.00002))
    np.savez(w/'percussion.npz',t=t,resp=resp,corr=corrs,mag=mag)
def bassview(b,e):
    z=np.load(w/'bass_features.npz'); p=z['p'];r=z['rms'];op=z['op'];q=z['resp']
    for u in range(b,e+1):
        i=(u-1)*16
        def token(j):
            n=p[j]
            return '.' if r[j]<.032 else (key(n)+('+' if op[j,n-24]>.62 else ''))
        print('%3d'%u,' '.join(token(j) for j in range(i,i+16)))
def drumview(b,e,sub=2):
    d=np.load(w/'percussion.npz');c=d['corr'];r=d['resp'];a=d['mag']
    for j in range((b-1)*32,e*32,sub):
        vals=np.r_[c[0,j,0],c[1,j,0],c[2,j,1],c[3,j,1],c[4,j,2],c[5,j,2],c[4,j,3],c[4,j,4]]
        print('%3d %4.1f'%(j//32+1,j%32/2),' '.join('%2d'%v for v in np.rint(a[:,j]*100)),':',' '.join('%2d'%v for v in np.rint(vals*100)))
if __name__=='__main__':
    if not (w/'bass_features.npz').exists():savebass()
    if not (w/'percussion.npz').exists():savedrums()
    bassview(1,24)
    drumview(19,19,1)
def drums():
    d=np.load(w/'percussion.npz')
    t=d['t'];c=d['corr'];r=d['resp'];m=d['mag']
    k=c[0,:,0]+c[1,:,0]
    out=[]
    for i,tt in enumerate(t):
        b=i//32+1; u=(i%32)/2
        if b>169:break
        def hit(name,number,v):
            out.append((tt,name,number,.061,int(np.clip(v,25,120)),b,u))
        # The low-frequency kick transient matches a consistent phase template
        # through the entire master, including the quieter lead-in rolls.
        kick=(k[i]>.078 and u%1==0 and b!=18)
        if (b in (119,169) and u<4) or (b in (78,145) and u==11.5) or (b==153 and 8<=u<12):kick=True
        if kick:hit('kick',36,min(117,49+k[i]*161) if u%1==0 else 78)
        mid=m[2,i];top=m[-1,i];shimmer=m[4,i];hi=m[3,i]
        if b==18 and u in [2,2.5,3,3.5,4,5,7,8,9,9.5,10,10.5,12,12.5,13,14]:
            hit('snare',38 if u<9 else 45,44+mid*441)
        elif (b in [119,169] and u in [9,10,12,13] and m[1,i]>.065):
            hit('snare',45,66+mid*225)
        elif u%1==0 and not kick:
            main=mid>.044 and (mid>1.18*top or mid>.07)
            aux=mid>.027 and u in (3,11) and hi>.032
            if (main or aux) and r[2,i,1]>r[2,i,0]*1.12 and b>8:
                hit('snare',38 if mid>.06 else 37,36+mid*419)
        # Ticks of the open hat are distinguished by their very bright upper
        # band, while repeated swells and the tails of crashes are suppressed.
        if u%1==0 and b!=18 and (b>8 or b==8 and u>=8):
            onset=top-r[-1,i,0];ch=c[4,i,2]+c[5,i,2]
            if (ch>.012 or (top>.037 and onset>.012 and top>.69*shimmer)) and (not kick or (u%4==2 and ch>.01)):
                hat=46 if top>.047 and (ch>.009 or u%4==2) else 42
                hit('hat',hat,32+top*437)
            elif (top>.023 and onset>.009 and u%2==1 and not kick and hi<.059 and b not in range(59,67)):
                hit('hat',42,25+top*302)
        if u==0 and b in [1,9,13,17,19,23,27,31,35,39,43,47,49,51,59,67,70,71,75,83,86,87,91,95,99,104,108,112,116,130,136,138,142,150,154,158,162,166]:
            if top>.027 or shimmer>.033:hit('crash',49,57+top*333)
        if (b,u) in [(79,4),(146,4),(119,14),(169,14)] and top>.027:hit('crash',49,78)
    return out
