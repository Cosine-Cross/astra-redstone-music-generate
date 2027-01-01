"""Package the command-independent redstone circuit and verify every block in storage."""
from packageworld import blockname,hashrecord,Save,n,Image,ImageDraw
from rail import *
from railcheck import audit
SCROLL='Kaguya_Redstone_Scroll'
def scrollmark():
    im=Image.new('RGB',(64,64),'#0a1427');d=ImageDraw.Draw(im)
    for i in range(64):d.line((0,i,63,i),fill=(12+i//5,25+i//3,44+i//3))
    d.ellipse((19,2,45,28),fill='#f7ce93')
    d.ellipse((26,-2,48,21),fill='#10203b')
    for x,y in [(8,6),(41,17),(57,9),(49,21),(15,18),(51,4)]:
        d.line((x-1,y,x+1,y),fill='#f5dcb0');d.line((x,y-1,x,y+1),fill='#f5dcb0')
    for i,c in enumerate(['#76ded5','#fbb468']):
        s=2*i-1
        for j in [0,1,2,3,4]:
            d.line((32+s*(1+j*2),29,32+s*(5+j*10),64),fill=c,width=2)
            for y in (32,37,45,58):
                x=32+round(s*(1+j*2)*(1+.13*(y-29)))
                r=round(1+(y-31)*.076)
                d.rectangle((x-r,y-r,x+r,y+r),fill='#fff4ce' if j%2==0 else '#da7953')
    return im
def verify_circuit(src):
    s=Save(src)
    assert int(s.data['DataVersion'])==5136 and list(s.data['spawn']['pos'])==[0,66,3]
    assert 'Player' not in s.data and not list((s.s/'players').rglob('*.dat'))
    assert 'file/camera.zip' in s.data['DataPacks']['Enabled']
    assert not n.load(s.s/'dimensions/minecraft/overworld/data/minecraft/chunk_tickets.dat')['data']
    assert not any(int(t.get('Score',0)) for t in n.load(s.s/'data/minecraft/scoreboard.dat')['data']['PlayerScores'])
    with zipfile.ZipFile(s.s/'datapacks/camera.zip') as z:
        assert not z.testzip()
        for fn in z.namelist():
            if fn.endswith('.mcfunction'):
                v=z.read(fn).decode()
                assert not any(s in v for s in ['playsound','setblock','fill ','clone ','summon ','schedule ','redstone_block','note_block'])
    notes=read_notes()
    expected=rail_layout(notes,MAXTIME)
    diff=[];types=Counter()
    for pos in sorted(expected,key=lambda p:(p[2]//16,p[0]//16,p[1])):
        b=s.block(*pos);t=blockname(b)
        req=expected[pos].split('[')[0]
        types[t]+=1
        if t!=req:diff.append([pos,t,req])
        if t=='repeater':
            props=b.get('properties',{}) if not isinstance(b,str) else {}
            assert props.get('facing','north')=='south' and props.get('powered','false')=='false' and int(props.get('delay','1'))==1
    print('Read all',len(expected),'blocks;',len(diff),'different',diff[:3],flush=True)
    assert not diff
    assert types['note_block']==7808 and types['calibrated_sculk_sensor']==2
    assert types['repeater']==34526
    for x in (-9,10):assert s.block(x,66,1)['properties']['power']=='10'
    output=MCDIR/'长卷版音符坐标.csv'
    md=0.
    with output.open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f)
        wr.writerow('原曲对应游戏刻 按钮后游戏刻 声部 音名 乐器 调音次数 X Y Z 播放距离'.split())
        for i,t,p in assigned(notes):
            x,y,z=p
            b=s.block(x,y,z)
            prop=b.get('properties',{}) if not isinstance(b,str) else {}
            assert blockname(b)=='note_block' and prop.get('instrument','harp')==t.i and int(prop.get('note','0'))==t.n
            assert blockname(s.block(x,y+1,z))=='air' and blockname(s.block(x,y-1,z))==t.block
            distance=dist((.5,78.62,14.5-(i+26)),(x+.5,66.5,z+.5))
            md=max(md,distance)
            wr.writerow([i,i+26,CN[t.part],key(t.sounded) if t.sounded else '',t.i,t.n,x,y,z,round(distance,2)])
    print('relay range',round(md,2),flush=True)
    assert md<33
    return types
def pack(name,test):
    audit(test,MAXTIME)
    src=WORLDDIR/name
    types=verify_circuit(src)
    out=w/'install'/SCROLL
    out.mkdir(exist_ok=True,parents=True)
    included=[]
    for f in src.rglob('*'):
        rel=f.relative_to(src)
        if f.name.endswith(('.lock','_old','.tmp')):continue
        if f.is_dir():(out/rel).mkdir(exist_ok=True,parents=True)
        if f.is_file():
            (out/rel).parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(f,out/rel)
            included.append(rel.as_posix())
    scrollmark().save(out/'icon.png');included.append('icon.png')
    assert set(included)=={q.relative_to(out).as_posix() for q in out.rglob('*') if q.is_file()}
    rec={f:hashrecord(out/f) for f in sorted(included)}
    (w/'scroll_files.json').write_text(json.dumps(rec,indent=2),encoding='utf8')
    target=MCDIR/(SCROLL+'.zip')
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for f in sorted(included):z.write(out/f,arcname=SCROLL+'/'+f)
    with zipfile.ZipFile(target) as z:
        assert z.testzip()==None
        for f,h in rec.items():assert hashlib.sha256(z.read(SCROLL+'/'+f)).hexdigest()==h
    print(target.name,target.stat().st_size,hashrecord(target))
if __name__=='__main__':pack(sys.argv[1],sys.argv[2])
