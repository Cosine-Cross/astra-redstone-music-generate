from validate import *
from collections import defaultdict,Counter
def from_view(m,field='onset'):
    onset=m[field]
    # start with frame maxima then assign very close attacks within a window
    return (np.median(onset[:,...],axis=0)*.46+onset[1:4].mean(0)*.32+onset.max(0)*.22)
def snap(t,p=None,free=True):
    b=int(np.floor(bar(t+.028)))
    z=(t-bt(b))*11.2
    if b in range(1,9) or 51<=b<=56 or 121<=b<=128 or (b==129 and z<7.65):
        q=round(z*.75)/.75
    elif 130<=b<=133: q=round(z*3)/3
    elif b==170 or (b==34 and z>11.8) or (b==137 and z>7.75) or (b==103 and 7.82<z<13.33) or (b==57 and z>3.6) or (b==136 and z>=5):
        q=z
    else:q=round(z)
    if free and abs(q-z)>.31: q=z
    return b,round(q,6),bt(b,q)
def get_notes(env,cut=.33):
    a=from_view(env)
    on=env['onset']
    filt=nd.maximum_filter1d(a,7,axis=0)
    i,n=np.where((filt==a)&(a>cut))
    win=nd.maximum_filter1d(on,5,axis=1)
    s=win[:,i,n].T
    return (i*.01,n+21,s)
def missed():
    env=models()
    t,p,s=get_notes(env,.32)
    l,n,b,u=map(np.array,zip(*melody()))
    lines=defaultdict(list);count=0
    for ti,pi,y in zip(t,p,s):
        m=(abs(l-ti)<.045)
        if pi<62 or ti<2.54 or ti>245.3:continue
        avg=y.mean()
        if avg<.445 and y[:4].mean()<.54:continue
        if not m.any():
            bb,uu,_=snap(ti,pi)
            lines[bb].append('%g%s/%d'%(round(uu,2),key(pi),avg*100));count+=1
        elif pi-n[m].max()>0 and avg>.62:
            bb,uu,_=snap(ti,pi)
            lines[bb].append('+%g%s/%d'%(round(uu,2),key(pi),avg*100));count+=1
    print(count)
    for b,r in lines.items():print(b,' '.join(r))
if __name__=='__main__':missed()
