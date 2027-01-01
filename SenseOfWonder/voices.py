"""All events are measured from the supplied recording. Unit = 1/24 quarter."""
from edition3 import *
from collections import Counter,defaultdict
from functools import lru_cache
unit=step/3
END=138*96
names=['主旋律','副旋律','钢琴和弦','弦乐','贝斯','鼓组']
r3=list(csv.reader((root/'三版/逐音表.csv').open(encoding='utf-8-sig')))[1:]
q4=[(int(r[8]),int(r[9]),int(r[5]),next(n for n in range(128) if nm(n)==r[7])) for r in r3 if r[6]=='待复核']
assert len(q4)==71
def stem(s):return np.memmap(w/f'{s}.f32',mode='r',dtype='f').reshape(-1,2)
@lru_cache(None)
def bp(s):
    z=np.load(w/f'bp_{s}.npz')
    return z['fr'],z['on']
def bpwin(s,i,j):
    a,b=bp(s)
    u=round(i*unit*22050/256);v=round(j*unit*22050/256)
    return a[u+1:min(v+1,u+16)].mean(0),b[u-1:u+4].max(0)
def snap(t):
    n=round(t/unit)
    # Retain straight, triplet and very short measured subdivisions.
    r=round(n/6)*6
    if abs(n-r)<=1:return r
    return n
def rms100(s):
    x=stem(s).mean(1);n=len(x)//441
    return np.sqrt((x[:441*n].reshape(n,-1)**2).mean(1))
def piano():
    z=np.load(w/'nn_piano.npz');o=z['reg_onset'];f=z['frame']
    t,k=np.where((o==nd.maximum_filter1d(o,7,axis=0))&(o>.38))
    r=rms100('piano');out=[]
    for u,c in zip(t,k):
        n=c+21
        if n<36 or n>100 or u<80 or u>17950 or r[u:u+8].max()<.009:continue
        a=snap((u-.005*100)/100)
        frame,_=bpwin('piano',a,a+6)
        if o[u,c]<.55 and frame[c]<.21 and f[u:u+8,c].max()<.7:continue
        if n>=84 and frame[c]<.19 and o[u,c-12]>.44 and o[u,c]<o[u,c-12]+.08:continue
        end=u+5
        while end<u+110 and f[end,c]>.28 and o[end,c]<.44:end+=1
        out.append([a,max(a+3,snap(end*.01)),int(n),int(np.clip(z['velocity'][u,c]*107,37,106))])
    return out
def tonal(s,low,high):
    a,on=bp(s);r=rms100(s);rate=22050/256
    e=E[stems.index(s)]
    out=[]
    for n in range(low,high+1):
        k=n-21;y=a[:,k]
        peaks=signal.find_peaks(on[:,k],height=.32,distance=6,prominence=.09)[0]
        active=nd.binary_closing(y>.28,structure=np.ones(4))
        for start,end in zip(np.flatnonzero(np.diff(np.r_[False,active].astype(int))==1),np.flatnonzero(np.diff(np.r_[active,False].astype(int))==-1)+1):
            if end-start<4 or start/rate>180.6:continue
            cuts=[start]+[int(z) for z in peaks[(peaks>=start+6)&(peaks<end-4)] if on[z,k]>.53]+[end]
            for i,j in zip(cuts,cuts[1:]):
                t=i/rate;u=round(t*100)
                if r[u:u+9].max()<.014:continue
                strength=y[i:j].max()
                h=e[2*u:2*u+18,n-48]
                if strength<.39 or (h[:,1].mean()<.016 and h[:,0].mean()<3.0):continue
                if n>84 and y[i:j].mean()<a[i:j,k-12].mean():continue
                begin=snap(t);finish=snap(j/rate)
                if finish-begin>=4:out.append([begin,finish,n,round(33+60*strength)])
    return sorted(out)
def bass():
    x=stem('bass').mean(1);r=rms100('bass')
    t=np.arange(0,180.5,.02);N=6144
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,N//2),N)
    p=np.arange(24,57);hzs=hz(p[:,None])*np.arange(1,6)
    ix=(hzs*32768/fs).round().astype(int)
    spec=np.vstack([np.abs(fft.rfft(frames[g]*np.hanning(N).astype('f'),32768,workers=4))[:,ix] for g in np.array_split(np.rint(t*fs).astype(int),120)])
    fundamental=spec[:,:,0];v=fundamental+np.minimum((spec[:,:,1:]*[.45,.35,.2,.13]).sum(2),fundamental+.15*spec[:,:,2])
    a,o=bp('bass');idx=np.round(t*22050/256).astype(int)
    score=v/(v.max(1)[:,None]+.5)+a[idx,3:36]*.64
    score=np.column_stack([score,np.where(r[::2][:len(t)]<.024,2,.48)])
    penalty=np.ones((34,34))*1.03;np.fill_diagonal(penalty,0)
    hist=[];val=score[0]
    for row in score[1:]:
        y=val[:,None]-penalty;hist.append(y.argmax(0));val=y.max(0)+row
    path=[val.argmax()]
    for h in hist[::-1]:path.append(h[path[-1]])
    path=np.array(path[::-1]);bound=np.r_[0,np.flatnonzero(np.diff(path))+1,len(path)]
    out=[]
    for u,j in zip(bound,bound[1:]):
        k=path[u]
        if k==33 or j-u<3:continue
        y=r[2*u:2*j:2];z=o[idx[u:j],k+3]
        attack=z+np.maximum(0,np.diff(np.r_[y[0],y]))/(y+.025)
        cuts=[u]+[u+d for d in signal.find_peaks(attack,distance=4,prominence=.28,height=.38)[0] if d>=4 and j-u-d>=3]+[j]
        for a1,a2 in zip(cuts,cuts[1:]):
            out.append([snap(a1*.02),snap(a2*.02),int(p[k]),int(np.clip(52+155*r[2*a1:2*a2].mean(),50,108))])
    return out
def drums():
    x=stem('drums').mean(1);N=2048;hop=147
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,N//2),N)[::hop]
    edges=np.searchsorted(fft.rfftfreq(N,1/fs),[30,115,260,650,2300,6000,14000,19000])
    z=[]
    for g in np.array_split(frames,90):
        v=np.abs(fft.rfft(g*np.hanning(N).astype('f'),workers=4))
        z.append(np.sqrt(np.add.reduceat(v**2,edges[:-1],axis=1)))
    v=np.vstack(z);v/=np.percentile(v,98,axis=0)
    res=[];hit={}
    for key,y,th,lag in [(36,v[:,0],.29,23),(38,.43*v[:,1]+.37*v[:,2]+.20*v[:,3],.26,20),(42,.4*v[:,4]+.6*v[:,5],.23,12)]:
        d=np.maximum(0,y-np.roll(y,6));d[:6]=0
        for ix in signal.find_peaks(d,height=th,distance=lag,prominence=th*.65)[0]:
            if ix>54150:continue
            a=snap(max(0,(ix-2)/300));p=key;strength=d[ix]
            if key==38 and (v[ix,2]+v[ix,3]<.50 or v[ix,0]>1.2*(v[ix,2]+v[ix,3])):continue
            if key==42:
                if any(abs(a-s)<3 for s in hit.get(38,[])) and strength<.69:continue
                if y[ix+6:ix+21].mean()>.48 and strength>.63:p=49 if y[ix+10:ix+42].mean()>.6 else 46
            hit.setdefault(key,[]).append(a)
            res.append([a,a+(10 if p in (46,49) else 3),p,int(np.clip(39+strength*62,43,120))])
    return sorted(res)
def extract():
    src={'piano':piano(),'other':tonal('other',48,96),'guitar':tonal('guitar',48,91),'bass':bass(),'drums':drums()}
    (w/'segments4.json').write_text(json.dumps(src,default=int))
    for s,v in src.items():print(s,len(v),Counter(n for i,j,n,a in v).most_common(5))
if __name__=='__main__':extract()
