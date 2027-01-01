"""Check played events, camera traces, the clean Anvil save, and every file in the published archive."""
import hashlib
from concert import *
from packageworld import Save,n,hashrecord,blockname,Image,ImageDraw
from events_audio import readtrace,verify

def verify_trace(test,data):
    verify(test,data)
    expected=Counter(readtrace(test+'_full'))
    lenses={}
    for name in ('full','solo','fixed','short'):
        start=SHORT if name=='short' else 0
        if name in ('short','fixed'):
            seen=Counter(readtrace(test+'_'+name))
            assert seen==Counter({t:n for t,n in expected.items() if t[0]>=start})
        values=np.loadtxt(SOURCE/(test+'_'+name+'_lens.csv'),delimiter=',')
        assert list(values[:,0])==list(range(start,END-1))
        for t,*point in values:
            t=int(t);i=shotat(t)
            a=atbar(SHOTS[i][0])
            b=atbar(SHOTS[i+1][0]) if i+1<len(SHOTS) else END
            gt=a+2*((t-a)//2)
            target=STILL if name=='fixed' else pos(i,min(gt+3,b-1))
            delta=np.array(point)-target
            delta[3]=(delta[3]+180)%360-180
            assert max(abs(delta))<.00015,(name,t,point,target)
        lenses[name]=values
        print(name,len(values),'verified camera ticks')
    log=(SOURCE/(test+'.txt')).read_text(encoding='utf-8-sig')
    assert 'PASS all buttons' in log and 'DONE '+test in log
    assert '/ERROR' not in log and 'AssertionError' not in log and 'Serialization errors' not in log
    assert 'PASS Shift exit' in log
    assert (lenses['full']==lenses['solo']).all()
    assert (lenses['full'][SHORT:]==lenses['short']).all()
    with (MCDIR/'月下演奏会分镜.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f)
        wr.writerow('镜头 小节 原曲秒数 游戏刻 时长秒 起点X 起点Y 起点Z 终点X 终点Y 终点Z 水平角 俯仰角 一分钟版'.split())
        for i,(bar,yaw,pit,a,b) in enumerate(SHOTS):
            start=atbar(bar);end=atbar(SHOTS[i+1][0]) if i+1<len(SHOTS) else END
            wr.writerow([i+1,bar,round(bt(bar),6) if bar else 0,start,(end-start)/20,*pos(i,start)[:3],*pos(i,end)[:3],yaw,pit,'是' if start>=SHORT else ''])
def verify_archive(src,data):
    s=Save(src)
    assert s.data['Version']['Name']=='26.4' and int(s.data['DataVersion'])==5136
    assert '月下演奏会' in s.data['LevelName'] and list(s.data['spawn']['pos'])==[0,74,10]
    assert 'Player' not in s.data and not list((s.s/'players').rglob('*.dat'))
    assert not n.load(s.s/'dimensions/minecraft/overworld/data/minecraft/chunk_tickets.dat')['data']
    assert not any(int(t.get('Score',0)) for t in n.load(s.s/'data/minecraft/scoreboard.dat')['data']['PlayerScores'])
    assert 'file/kaguya.zip' in s.data['DataPacks']['Enabled']
    with zipfile.ZipFile(s.s/'datapacks/kaguya.zip','r') as z:
        assert z.testzip()==None
        assert all(a.endswith(('.mcfunction','.mcmeta','.json')) for a in z.namelist())
        assert all(b'playsound' not in z.read(a) for a in z.namelist() if a.endswith('.mcfunction'))
    cells,signs=layout(data)
    diff=[]
    for p,v in sorted(cells.items(),key=lambda item:(item[0][2]//16,item[0][0]//16,item[0][1])):
        got=blockname(s.block(*p))
        if got!=v.split('[')[0]:diff.append((p,v,got))
    print('Read-back',len(cells),'blocks; mismatched',len(diff),diff[:3])
    assert not diff
    for t in array(data):
        b=s.block(*t.pos)
        assert b['properties']['instrument']==t.i and int(b['properties'].get('note',0))==t.n
        assert blockname(s.block(*t.power))=='air' and blockname(s.block(t.x,t.y+1,t.z))=='air'
    for x,fn,a,b,*_ in KEYS:
        q=next(v for v in s.chunk(x//16,0)['block_entities'] if (v['x'],v['y'],v['z'])==(x,74,8))
        assert list(q['front_text']['messages'])[1:3]==[a,b]
    print('Ready',s.data['LevelName'])
def badge():
    img=Image.new('RGB',(64,64),'#0C1027')
    d=ImageDraw.Draw(img)
    for i in range(64):d.line((0,i,63,i),fill=(12+i//4,19+i//2,37+i//2))
    for x in range(64):
        for y in range(46):
            if hypot(x-27,y-20)<16.5 and hypot(x-34,y-16)>14:
                img.putpixel((x,y),(255,238-y,191-y))
    for x,y,r in [(41,21,2),(51,9,1),(12,5,1),(32,12,1),(5,28,1)]:
        d.line((x-r,y,x+r,y),fill='#f7e9d0');d.line((x,y-r-1,x,y+r+1),fill='#f7e9d0')
    for j,col in enumerate(('#69e1de','#e9b2e1','#ffca8a')):
        for s in (-1,1):d.rectangle((31+s*(j*7+13),38-j*5,32+s*(j*7+13),43),fill=col)
    for i in range(12):d.rectangle((2+i*5,46,5+i*5,62),fill='#f9f4e2' if i!=6 else '#ffbd65')
    for i in [0,1,3,4,5,7,8,10]:d.rectangle((5+i*5,46,7+i*5,55),fill='#101e31')
    return img
def export_live(name,test):
    data=read_notes()
    src=WORLDDIR/name
    verify_trace(test,data)
    verify_archive(src,data)
    out=w/'install'/NAME
    out.mkdir(exist_ok=True,parents=True)
    manifest={}
    for f in src.rglob('*'):
        if not f.is_file() or f.name.endswith(('.lock','_old','.tmp')):continue
        rel=f.relative_to(src)
        assert not any(v in rel.parts for v in ['players','playerdata','stats','advancements'])
        dest=out/rel
        dest.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(f,dest)
        manifest[rel.as_posix()]=hashrecord(f)
    badge().save(out/'icon.png')
    manifest['icon.png']=hashrecord(out/'icon.png')
    assert manifest=={p.relative_to(out).as_posix():hashrecord(p) for p in out.rglob('*') if p.is_file()}
    (w/'live_files.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    target=MCDIR/(NAME+'.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for p in sorted(manifest):z.write(out/p,arcname=NAME+'/'+p)
    with zipfile.ZipFile(target) as z:
        assert z.testzip()==None and len(z.namelist())==len(manifest)
        for p,d in manifest.items():assert hashlib.sha256(z.read(NAME+'/'+p)).hexdigest()==d
    print('ZIP',len(manifest),target.name,target.stat().st_size,hashrecord(target))
if __name__=='__main__':export_live(sys.argv[1],sys.argv[2])
