from pulse import *
import sys, functools
spb=60/168
t0=29*spb/4
bar_len=4*spb
nbar=171
def bt(b,pos=0):return t0+((b-1)*4+pos/4)*spb
def bar(t):return (t-t0)/bar_len+1
def read(stem):return np.memmap(w/(stem+'.f32'),'<f',mode='r').reshape(-1,2)
def mono(stem):return read(stem).mean(1)
def frames(x,t,d,off=0):
    idx=np.round((np.asarray(t)+off)*fs).astype(int)
    return np.lib.stride_tricks.sliding_window_view(x,round(d*fs),axis=0)[idx]
@functools.lru_cache(maxsize=20)
def nn(view,field='reg_onset'):
    return np.load(w/('nn_'+view+'.npz'))[field][:round(duration*100)]
def peaks(view='piano',thresh=.35):
    o=nn(view)
    pk=nd.maximum_filter1d(o,7,axis=0)
    tf,m=np.where((o==pk)&(o>=thresh))
    return tf/100,m+21,o[tf,m]
def overview(view='piano',begin=1,end=nbar):
    t,n,s=peaks(view,.23)
    g=(t-t0)/bar_len
    d=mono('drums')
    a=mono('bass')
    p=mono('piano')
    for b in range(begin,end+1):
        ut=bt(b,np.arange(16))
        m=(g>=b-1-.024)&(g<b-.024)
        rm=lambda x:np.mean(frames(x,ut,.07)**2,axis=-1)**.5
        db=rm(d);ab=rm(a)
        dlow=np.abs(fft.rfft(frames(d,ut,.074,.014),axis=1)[:,3:10]).max(1)/500
        dhigh=np.abs(fft.rfft(frames(d,ut,.06),axis=1)[:,300:1000]).mean(1)/3
        pattern=''.join('K' if k>.55 else 'S' if z>1.5 else '+' if z>.6 else '.' for k,z in zip(dlow,dhigh))
        mel=[]
        for side in [(n<60),(n>=60)]:
            pitch=n[m&side]
            if side is None:continue
            sel=(m&side)
            out=[]
            for i in range(16):
                z=sel& (np.floor((g-b+1)*16+.38)==i)
                if not z.any():out.append('.');continue
                pc=n[z][np.argmax(s[z]*np.where(n[z]<96,1,.67))]
                out.append('CcDdEFfGgAaB'[pc%12] if pc<96 else '!')
            mel.append(''.join(out))
        z=m&(n>=60)&(s>.5)
        print('%3d %6.2f %s %s %s | %2d'%(b,ut[0],pattern,*mel,np.sum(z)))
def show(b,e=None,view='piano',cut=.35,lo=21,hi=108,fmt=0):
    if e==None:e=b
    t,n,s=peaks(view,cut)
    g=(t-t0)/bar_len
    for row in range(b,e+1):
        sel=(g>row-1-.022)&(g<row-.022)&(n>=lo)&(n<=hi)
        tg=(g[sel]+1-row)*16
        buf=[]
        ls=-1
        for p,x,y in zip(tg,n[sel],s[sel]):
            if p-ls>.32:
                buf.append(('%.2f'%p if fmt else (str(round(p)) if abs(round(p)-p)<.23 else '%.1f'%p))+':')
                ls=p
            buf[-1]+=nm(x)+('=%02d'%round(100*y) if fmt else '' if y>=.65 else '*' if y>=.4 else '?')
        print('%3d %6.2f '%(row,bt(row))+' '.join(buf))
if __name__=='__main__':
    if len(sys.argv)==1:overview()
    else:show(*[int(v) if v.isdigit() else float(v) if '.' in v else v for v in sys.argv[1:]])
