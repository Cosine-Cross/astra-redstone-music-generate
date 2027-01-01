from spectral import *
def profile(b,e=None,div=16,lo=60,hi=106,views=('piano','clean','original'),stem='piano',detail=False):
    if not e:e=b
    ts=np.arange((e-b+1)*div)*bar_len/div+bt(b)
    x=read(stem)
    o=np.stack([nn(v) for v in views])
    onsets=np.array([o[:,round(t*100)-2:round(t*100)+3].max(axis=1) for t in ts])
    pc=np.arange(lo,hi+1)
    freq=hz(pc)
    pre=frames(x,ts,min(bar_len/div,.085),-min(bar_len/div,.085)+.003)
    post=frames(x,ts,min(bar_len/div,.085),.003)
    def peak(ww):
        n=ww.shape[-1]
        win=np.hanning(n)
        fk=np.exp(-2j*np.pi/fs*np.outer(np.arange(n),freq*2**(np.clip((pc-60)*.003,0,.13)/12)))
        y=(ww*win)@fk*4/n
        return (np.abs(y)**2).mean(1)**.5
    a=peak(post)
    p=peak(pre)
    # omit a neighbour dominated by a louder peak
    conf=np.clip(2.3*(a/(nd.maximum_filter1d(a,3,axis=1)+.001)-.56),.04,1)
    gain=(a-.85*p)*conf
    prob=onsets[:,:,lo-21:hi-20]
    for j,t in enumerate(ts):
        sc=prob[j].max(0)*.6+prob[j].mean(0)*.4
        z=np.where((sc>.35)|(gain[j]>.057)|((gain[j]>.02)&(sc>.17)))[0]
        if detail:
            print('%3d:%02d'%((b+j//div),j%div),' '.join('%s %s (%d/%d)'%(nm(pc[i]),'/'.join('%02d'%round(100*v) for v in prob[j,:,i]),round(a[j,i]*1000),round(p[j,i]*1000)) for i in z))
        else:
            if j%div==0: print('%3d'%(b+j//div),end=' ')
            print(''.join(nm(pc[i])+('?' if sc[i]<.38 else '*' if gain[j,i]<.022 else '') for i in z) or '.',end=' ' if j%div!=div-1 else '\n')
if __name__=='__main__':
    v=sys.argv[1:]
    profile(*[int(a) for a in v[:5]],detail=len(v)>5)
