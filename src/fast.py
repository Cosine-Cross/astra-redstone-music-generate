from spectral import *
def zoom(b,first,last,steps=.25,lo=430,n=3,stem='piano'):
    x=read(stem)
    for j in np.arange(first,last,steps):
        f,v=ridges(x,bt(b,j)-.002,max(.021,steps/11.2*1.36),lo)
        print('%.2f '%j+' '.join('%.1f=%d'%(midi(freq),amp*1000) for freq,amp in zip(f[:n],v) if amp>.024))
def mini(b,first,last,steps=.25,lo=430,n=1,stem='piano'):
    x=read(stem)
    print('%d[%s]'%(b,first),end=' ')
    for j in np.arange(first,last,steps):
        f,v=ridges(x,bt(b,j)-.002,max(.021,steps/11.2*1.36),lo)
        print('/'.join(nm(round(midi(freq)))+('+' if midi(freq)%1>.25 and midi(freq)%1<.5 else '-' if .5<=midi(freq)%1<=.75 else '')+str(round(amp*100)) for freq,amp in zip(f[:n],v) if amp>.024) or '.',end=' ')
    print()
if __name__=='__main__':
    zoom(*[int(v) if v.isdigit() else float(v) if '.' in v else v for v in sys.argv[1:]])
