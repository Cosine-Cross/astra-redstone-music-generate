"""Use 24 divisions per quarter so both 32nds and 16th triplets remain exact."""
from export import sub, ET, D, np
def write(ns,groups):
    root=ET.Element('score-partwise',version='4.0')
    sub(sub(root,'work'),'work-title','sense of wonder · 第三版')
    sub(sub(sub(root,'part-list'),'score-part',id='P1'),'part-name','Melody')
    part=sub(root,'part',id='P1')
    ix=np.full(138*96,-1)
    for k,(i,j,*_) in enumerate(ns):ix[i:j]=k
    trip={a+u*l:(u,l) for a,l in groups.items() for u in range(3)}
    types={96:'whole',48:'half',24:'quarter',12:'eighth',6:'16th',3:'32nd'}
    for b in range(138):
        m=sub(part,'measure',number=str(b+1))
        if b==0:
            attr=sub(m,'attributes');sub(attr,'divisions',24)
            time=sub(attr,'time');sub(time,'beats',4);sub(time,'beat-type',4)
            clef=sub(attr,'clef');sub(clef,'sign','G');sub(clef,'line',2)
            dr=sub(m,'direction');mm=sub(sub(dr,'direction-type'),'metronome')
            sub(mm,'beat-unit','quarter');sub(mm,'per-minute',178);sub(dr,'sound',tempo='178')
        i=b*96
        while i<(b+1)*96:
            k=ix[i];u,l=trip.get(i,(-1,0))
            if u<0:
                limit=min([z for z in groups if i<z<(b+1)*96]+[(b+1)*96])
                l=next(q for q in types if i%q==0 and i+q<=limit and np.all(ix[i:i+q]==k))
            assert np.all(ix[i:i+l]==k)
            note=sub(m,'note');ties=[]
            if k<0:sub(note,'rest')
            else:
                start,end,p=ns[k][:3]
                label='C Db D Eb E F Gb G Ab A Bb B'.split()[p%12]
                pt=sub(note,'pitch');sub(pt,'step',label[0])
                if len(label)>1:sub(pt,'alter',-1)
                sub(pt,'octave',p//12-1)
                if i>start:ties.append('stop')
                if i+l<end:ties.append('start')
            sub(note,'duration',l)
            for typ in ties:sub(note,'tie',type=typ)
            sub(note,'type',types[l if u<0 else l*3//2])
            if u>=0:
                tm=sub(note,'time-modification')
                sub(tm,'actual-notes',3);sub(tm,'normal-notes',2)
            if ties or u in (0,2):
                el=sub(note,'notations')
                for typ in ties:sub(el,'tied',type=typ)
                if u in (0,2):sub(el,'tuplet',type='start' if u==0 else 'stop')
            i+=l
    ET.ElementTree(root).write(D/'主旋律.musicxml',encoding='utf-8',xml_declaration=True)
