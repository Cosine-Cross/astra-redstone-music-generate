"""Main line tracing specific to the supplied 178 BPM mix."""
from evidence import *
import csv, json, mido, subprocess
def sample(v,hz,dt=.025):
    return v[np.round((times+dt)*hz).astype(int).clip(0,len(v)-1),27:80]
def load():
    b={}
    for s in ('clean','original','other','piano'):
        n=np.load(w/f'bp_{s}.npz')
        b[s]=sample(n['fr'],22050/256)
    networks=[]
    for view in ['original','original_3','clean','piano']:
        path=w/f'nn_{view}.npz'
        if not path.exists():continue
        n=np.load(path)
        f=sample(n['frame'],100)
        onset=sample(nd.maximum_filter1d(n['reg_onset'],7,axis=0),100,.009)
        networks.append((f,onset))
    fr,on=[.55*np.mean(t,0)+.45*np.max(t,0) for t in zip(*networks)]
    bp=.28*b['original']+.32*b['clean']+.40*np.maximum.reduce(list(b.values()))
    a={s:np.load(w/f'energy_{s}.npz')['e'] for s in ('original','other','piano','guitar')}
    return a,bp,fr,on
def trace():
    a,bp,fr,on=load()
    e=.4*a['original']+.6*np.maximum.reduce(list(a.values())[1:])
    fund=e[:,:,0]
    edge=fund/(.018+nd.maximum_filter1d(fund,3,axis=1))
    harm=(e[:,:,1:]*np.array([1,.86,.72,.6,.55,.48])).sum(2)
    power=(fund+.75*np.minimum(harm,.04+fund*3))*edge**.65
    local=nd.maximum_filter1d(power[:,12:].max(1),7)[:,None]
    vol=np.sqrt((power/(local+.04)).clip(0,1))
    higher=np.clip((pitches-59)/17,0,1)
    h={s:np.load(w/f'h_{s}.npy') for s in ('original','other','piano','guitar')}
    bars=times[:,None]/step/32+1
    hp=.34*h['original']+.66*np.maximum.reduce([h[s] for s in ('piano','guitar','other')])
    violin=((bars>=14)&(bars<26))|((bars>=45)&(bars<58))|((bars>=102)&(bars<135))
    hp=np.where(violin,.68*h['other']+.32*hp,hp)
    clarity=hp/(1.3+nd.maximum_filter1d(hp[:,10:].max(1),3)[:,None])
    strength=1.35*vol+1.38*bp+.42*fr+.40*higher-.052*np.maximum(65-pitches,0)+1.64*clarity**2
    strength+=np.where(violin,.29*higher,0)
    run=(bars>=26.2)&(bars<29.9)
    strength+=np.where(run,1.8*(h['other']/12)**2*(pitches>=73)-1.6*(pitches<73),0)
    strength[:,pitches<55]=-2
    strength[:,pitches>=96]-=.42
    strength[:32]=-5
    strength[times>=180.56]=-5
    hit=(fund-np.roll(fund,1,0)).clip(0)/(.045+fund)
    attack=on*1.42+.58*hit
    score=np.column_stack((strength,np.full(len(times),1.84)))
    attack=np.column_stack((attack,np.zeros(len(times))))
    cost=.74+.039*np.minimum(abs(pitches[None,:]-pitches[:,None]),13)
    cost=np.pad(cost,((0,1),(0,1)),constant_values=.61)
    np.fill_diagonal(cost,0)
    hist=[];v=score[0]
    for i in range(1,len(score)):
        trans=v[:,None]-cost+attack[i][None,:]*(cost>0)
        if i%2:trans-=.68*(cost>0)
        hist.append(trans.argmax(0))
        v=trans.max(0)+score[i]
    path=[v.argmax()]
    for h in reversed(hist):path.append(h[path[-1]])
    path=np.array(path[::-1]);path[path==len(pitches)]=-1
    again=(path==np.roll(path,1))&(path>=0)
    split=(path!=np.roll(path,1))
    for i in np.where(again)[0]:
        n=path[i]
        if i%2==0 and on[i,n]>.47 and on[i,n]>max(on[i-1,n],on[i+1,n])+.08 and (hit[i,n]>.14 or on[i,n]>.65):split[i]=True
    starts=np.r_[0,np.flatnonzero(split),len(times)]
    out=[]
    for i,j in zip(starts,starts[1:]):
        n=path[i]
        if n<0:continue
        if j-i==1 and strength[i,n]<1.7 and on[i,n]<.38:continue
        region=strength[i:j].mean(0); alt=np.argsort(region)[::-1]
        rival=next(m for m in alt if m!=n)
        out.append([i,j,int(pitches[n]),round(float(region[n]-region[rival]),2),int(pitches[rival]),round(float(on[i,n]),2)])
    return out
if __name__=='__main__':
    notes=trace()
    (w/'path.json').write_text(json.dumps(notes,default=int))
    print(len(notes))
