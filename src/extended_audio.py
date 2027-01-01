"""Two diagnostic renders. Physical rail playback, and sample-time playback free of tick rounding."""
from events_audio import *
from railcheck import audit
from rail import MAXTIME
if __name__=='__main__':
    name=sys.argv[1]
    audit(name,MAXTIME)
    data=read_notes()
    full=[(tick-26,*row) for tick,*row in readtrace(name+'_rail')]
    render(full,'scroll',scroll=True)
    exact=[(round(e.t*fs),*k.pos,k.i,k.n) for tk,m,e in events(data) for k in paired(m)]
    assert len(exact)==len(full)
    assert len(set(round(e.t*fs) for e in data if e.part=='lead'))==1606
    render(exact,'precise',rate=fs)
    print('Physical rail and original score timing',len(full),len(exact))
