from scoreview import *
def ridges(x,start,width=.089,cut=90):
    segment=x[round((start+.002)*fs):round((start+width+.002)*fs)]
    if segment.ndim==1:segment=segment[:,None]
    sig=segment*np.hanning(len(segment))[:,None]
    n=16384
    sp=(np.abs(fft.rfft(sig,n,axis=0))**2).mean(1)**.5
    pk=signal.find_peaks(sp,distance=5)[0]
    pk=pk[(pk*fs/n>=cut)&(pk*fs/n<10000)]
    p=pk[np.argsort(sp[pk])[::-1]]
    y=np.log(sp.clip(1e-9))
    f=(p+.5*(y[p+1]-y[p-1])/(2*y[p]-y[p-1]-y[p+1]))*fs/n
    return f,sp[p]*4/len(sig)
def audit(b,e=None,sub=16,stem='piano',cut=240,levels=6,threshold=.25,view='piano',fmt=0):
    x=read(stem)
    if not e:e=b
    t,n,s=peaks(view,threshold)
    for k in range(b,e+1):
        for i in range(sub):
            tt=bt(k,i*16/sub)
            peaksf,amps=ridges(x,tt,bar_len/sub,cut)
            pc=midi(peaksf)
            p=np.rint(pc).astype(int)
            sel=(t>=tt-.026)&(t<tt+bar_len/sub-.026)&(n>midi(cut)-1)
            print('%3d.%02d  '%(k,i)+' '.join((('%s%s%02d/%03d'%(nm(h),'+' if v>=h else '-',round(abs(v-h)*100),round(y*1000))) if fmt else ('%s.%02d'%(nm(h),round(y*1000)))) for h,v,y in zip(p[:levels],pc,amps))+'    '+' '.join('%s=%02d'%(nm(h),round(u*100)) for h,u in zip(n[sel],s[sel])))
if __name__=='__main__':audit(*[int(v) if v.isdigit() else float(v) if '.' in v else v for v in sys.argv[1:]])
