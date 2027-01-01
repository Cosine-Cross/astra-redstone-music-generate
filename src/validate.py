from lead import *
import csv
VIEWS=['original','piano','kp','clean','clean_-3','clean_2','kp_-4','kp_3']
def models(cache=True):
    if (w/'evidence.npz').exists() and cache: return dict(np.load(w/'evidence.npz'))
    ev={}
    o=np.stack([nn(v) for v in VIEWS])
    ev['onset']=o
    for field in ['frame','velocity','reg_offset']:
        ev[field]=np.stack([nn(v,field) for v in ('clean','kp','piano')]).mean(0)
    for v in ['piano','clean','original','kp']:
        r=np.load(w/('bp_%s.npz'%v))
        for field in ['on','fr']:
            ev['bp'+field]=ev.get('bp'+field,0)+r[field]*.25
    np.savez(w/'evidence.npz',**ev)
    return ev
def evidence(ts,pc,env=None):
    if env is None:env=models()
    onset=env['onset']; prob=[];vel=[];frame=[];bp=[]
    for t,n in zip(ts,pc):
        i=round(t*100);k=n-21;j=round(t*22050/256)
        o=onset[:,i-2:i+4,k].max(1)
        prob.append(o)
        frame.append(env['frame'][i:i+10,k].max())
        vel.append(env['velocity'][i:i+4,k].max())
        bp.append(env['bpfr'][j:j+9,k].max())
    p=np.array(prob)
    # Precision spectral test in original L/R and the separated piano.
    # Fit a slightly detuned sinusoid near each target piano fundamental.
    f0=hz(pc)*(2.**(np.clip((pc-60)*.0035,0,.145)/12))
    def gain(tlen,off,sig):
        k=round(tlen*fs);win=np.hanning(k).astype('f')
        r=[]
        for k0 in range(0,len(ts),128):
            ii=slice(k0,k0+128)
            a=frames(sig,ts[ii],tlen,off)*win
            osc=np.exp((-2j*np.pi/fs)*f0[ii,None]*np.arange(k,dtype='f')[None,:]).astype('complex64')
            r.append(np.mean(abs((a*osc[:,None]).sum(axis=-1))**2,axis=1)**.5*(4/k))
        return np.concatenate(r)
    piano=read('piano')
    amp=gain(.071,.006,piano)
    before=gain(.071,-.068,piano)
    mix=gain(.071,.006,au)
    short=gain(.04,.005,piano)
    return dict(peak=p.max(1),mean=p.mean(1),direct=p[:,1:4].max(axis=1),
        frame=np.array(frame),vel=np.array(vel),bp=np.array(bp),amp=amp,pre=before,mix=mix,short=short)
def grade(o):
    # Diagnostics are evidence strengths, not probability of correctness.
    s=np.maximum(o['amp'],o['short']*.92)
    strength=(.48*o['mean']+.25*o['direct']+.17*o['peak']+.10*o['frame'])
    strong=(strength>.56)|((o['peak']>.68)&(s>.047)&(s>.85*o['pre']))|((s>.105)&(s>1.43*o['pre']))
    weak=((strength<.28)&((s<.045)|(s<o['pre']*1.15)))|((s<.026)&(strength<.35))
    return np.where(strong,2,np.where(weak,0,1))
def check():
    t,p,b,u=map(np.array,zip(*melody()))
    o=evidence(t,p)
    gd=grade(o)
    print('review / secondary / primary',np.bincount(gd))
    for i in np.where(gd==0)[0]:print('%d/%4.2f %s N%02d/%02d F%02d %d>%d'%(b[i],u[i],key(p[i]),o['peak'][i]*100,o['mean'][i]*100,o['frame'][i]*100,o['pre'][i]*1000,o['amp'][i]*1000))
    with open(w/'check.csv','w',newline='') as f:
        c=csv.writer(f);c.writerow(['bar','step','time','pitch','note',*o.keys(),'rank'])
        for i in range(len(b)):
            c.writerow([b[i],u[i],t[i],p[i],key(p[i]),*[round(a[i],4) for a in o.values()],gd[i]])
if __name__=='__main__':check()
