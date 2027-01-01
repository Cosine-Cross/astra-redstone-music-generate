from rail import *
from events_audio import readtrace
def audit(name,ticks,offset=26):
    model=assigned(read_notes(),ticks)
    got=Counter(readtrace(name+'_rail'))
    gold=Counter((i+offset,*p,k.i,k.n) for i,k,p in model)
    print('physical relay test, observed',sum(got.values()),'expected',sum(gold.values()),'missing',sum((gold-got).values()),'extra',sum((got-gold).values()))
    if got!=gold:
        print('First missing',list(gold-got)[:8])
        print('First extra',list(got-gold)[:8])
        print('last observed',list(got)[-5:])
        c={k[1:]:k[0] for k in gold}
        print('offsets',Counter(a[0]-c.get(a[1:],-1) for a in got).most_common(8))
        raise ValueError('Trace mismatch')
    assert len({p for t,k,p in model})==len(model)
    print('First event, last event:',min(got),max(got))
if __name__=='__main__':audit(sys.argv[1],int(sys.argv[2]))
