"""Build the self-contained single-player concert data pack for Java 26.4."""
from showfx import *
def make(path,data):
    files={}
    def fn(key,cmd):
        text='\n'.join(cmd)+'\n'
        assert 'playsound' not in text and 'schedule ' not in text
        name='data/kaguya/function/'+key+'.mcfunction'
        assert name not in files
        files[name]=text
    files['pack.mcmeta']=J(dict(pack=dict(description='KAGUYA  /  月下演奏会    ·    BlackY',min_format=[129,0],max_format=[129,0])))
    for k in ('load','tick'):files['data/minecraft/tags/function/'+k+'.json']=J(dict(values=['kaguya:'+k]))
    fn('seat',['tp @s 0.5 74 10.5 180 9.35'])
    fn('home',['execute if entity @s[gamemode=spectator] run spectate','gamemode creative @s',
               'function kaguya:seat','tag @s remove kg.show','title @s clear'])
    fn('clear',['execute as @a[tag=kg.show] run function kaguya:home',
                'kill @e[type=minecraft:item_display,tag=kg.rig]',*resetfx()])
    zero=['scoreboard players set #'+q+' kg 0' for q in ['pos','run','solo','still','wait','idle','loop','cue']]
    fn('reset',zero+['function kaguya:clear'])
    fn('load',['scoreboard objectives add kg dummy',*zero,'tag @a remove kg.welcome']+
       ['scoreboard players set #btn_'+name+' kg 0' for _,name,*_ in KEYS])
    fn('welcome',['tag @s add kg.welcome','function kaguya:home','function kaguya:clear',
        'title @s actionbar '+J(label('右击金色按钮开演    ·    蓝色看一分钟    ·    Shift 退场'))])
    tick=['execute if score #run kg matches 0 if entity @a[tag=kg.show] run function kaguya:clear',
          'execute if score #run kg matches 0 as @a[tag=!kg.welcome] run function kaguya:welcome',
          'execute if score #run kg matches 0 run function kaguya:panel',
          'execute if score #run kg matches 1 run function kaguya:live']
    fn('tick',tick)
    panel=[]
    for x,name,*_ in KEYS:
        cond='block %d 75 7 minecraft:polished_blackstone_button[powered=true]'%x
        panel+=['execute if '+cond+' if score #btn_'+name+' kg matches 0 run function kaguya:'+name,
                'execute store success score #btn_'+name+' kg if '+cond]
    # The panel is checked only while the stage is idle.
    fn('panel',panel)
    fn('live',[
        'execute as @a[tag=kg.show] if predicate {type:"minecraft:entity_properties",entity:"this",predicate:{"minecraft:type_specific/player":{input:{sneak:true}}}} run function kaguya:stop',
        'execute if score #run kg matches 1 if score #wait kg matches 0 run return run function kaguya:advance',
        'execute if score #run kg matches 1 if score #wait kg matches 1.. run function kaguya:wait'])
    fn('stop',['function kaguya:reset',line('已退场    ·    金色全曲    /    蓝色一分钟    /    绿色固定镜头',CYAN)])
    fn('end',['execute if score #loop kg matches 0 run function kaguya:finish',
              'execute if score #loop kg matches 1 run function kaguya:restart'])
    fn('finish',['function kaguya:reset',line('KAGUYA     /     BlackY      ·      演奏结束')])
    fn('restart',['scoreboard players operation #pos kg = #cue kg','function kaguya:begin'])
    fn('begin',['function kaguya:clear','scoreboard players set #run kg 1',
                'scoreboard players set #wait kg 60','tag @a add kg.show',*piano(),
                'title @a clear',
                'execute if score #still kg matches 1 run function kaguya:stillcam',
                'execute if score #still kg matches 0 run function kaguya:place',
                'gamemode spectator @a[tag=kg.show]',
                line('3    /    即将开演     ·     F1 隐藏界面     ·     Shift 返回')])
    place=[];take=[]
    def createrig(j,p):
        return 'summon minecraft:item_display '+angles(p[:3])+' {Tags:["kg.rig","kg.cam%d"],teleport_duration:3,Rotation:[%.3ff,%.3ff]}'%(j%2,p[3],p[4])
    for i,(b,*_) in enumerate(SHOTS):
        stop=atbar(SHOTS[i+1][0]) if i+1<len(SHOTS) else END
        cond=f'execute if score #pos kg matches {atbar(b)}..{stop-1} run '
        place.append(cond+f'function kaguya:rig/{i}')
        nxt=(i+1)%len(SHOTS)
        fn('rig/'+str(i),[createrig(i,pos(i,atbar(b))),createrig(i+1,pos(nxt,atbar(SHOTS[nxt][0])))])
        take.append(cond+cut(i))
    fn('place',place)
    fn('stillcam',[createrig(0,STILL)])
    fn('take',take)
    fn('wait',[
          'execute if score #wait kg matches 44 if score #still kg matches 0 run function kaguya:take',
          'execute if score #wait kg matches 44 if score #still kg matches 1 run '+cut(0),
          'execute if score #wait kg matches 40 run '+line('2     /     K A G U Y A     ·     BlackY'),
          'execute if score #wait kg matches 20 run '+line('1     /     168 BPM'),
          'execute if score #wait kg matches 1 run title @a clear',
          'scoreboard players remove #wait kg 1'])
    starters=[('play',0,0,0,0),('short',SHORT,0,0,0),('fixed',0,1,0,0),('solo',0,0,1,0),('repeat',0,0,0,1)]
    for b,title in chapters:starters.append((f'part/{b:03d}',atbar(b),0,0,0))
    for name,t,still,solo,loop in starters:
        fn(name,['scoreboard players set #'+k+' kg '+str(v) for k,v in [('pos',t),('cue',t),('solo',solo),('still',still),('loop',loop)]]+['function kaguya:begin'])
    opts=[label('  ▶ 全曲    ',GOLD,'play'),label('一分钟    ',CYAN,'short'),label('定机    ','#92EDBD','fixed'),label('主旋律    ',PINK,'solo'),label('循环全曲    ',FOG,'repeat'),label('退场','#FFA8A0','stop')]
    menu=['tellraw @a '+J(label('  KAGUYA    /    BlackY       ·       点选段落开始演奏'))]
    for i in range(0,len(chapters),3):
        menu.append('tellraw @a '+J([label('  '+tm(atbar(b)/20)+' '+title+'   ',[GOLD,FOG,CYAN][j],f'part/{b:03d}') for j,(b,title) in enumerate(chapters[i:i+3])]))
    menu+=['tellraw @a '+J(opts),line('按 T 选段     ·     Esc 暂停单人游戏     ·     Shift 退场',PINK)]
    fn('menu',menu)
    cam=camera(data);fx=lightshow(data)
    frame=defaultdict(list)
    # All notes use the same power contacts as the validated physical Moonstage.
    for tk,k,e in events(data):
        for block in ('redstone_block','air'):
            frame[tk].append(('' if e.part=='lead' else 'execute if score #solo kg matches 0 run ')+
                'setblock %d %d %d minecraft:%s'%(*k.power,block))
    for t,cmds in cam.items():
        for s in cmds:frame[t].append('execute if score #still kg matches 0 run '+s)
    for t,cmds in fx.items():frame[t].extend(cmds)
    pages=defaultdict(list)
    for t,cmds in sorted(frame.items()):
        fn('e/'+str(t),cmds)
        pages[t//24].append(f'execute if score #pos kg matches {t} run function kaguya:e/{t}')
    groups=defaultdict(list)
    for n,cmds in pages.items():
        fn('p/'+str(n),cmds)
        groups[n//16].append(f'execute if score #pos kg matches {24*n}..{24*n+23} run function kaguya:p/{n}')
    route=[]
    for n,cmds in groups.items():
        fn('g/'+str(n),cmds)
        route.append(f'execute if score #pos kg matches {384*n}..{384*n+383} run function kaguya:g/{n}')
    fn('advance',route+['scoreboard players add #pos kg 1',f'execute if score #pos kg matches {END}.. run function kaguya:end'])
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for k,a in sorted(files.items()):
            f=zipfile.ZipInfo(k,date_time=(2026,12,31,0,0,0));f.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(f,a.encode('utf8'))
    print(len(files),'data files',path.stat().st_size,'bytes.')
def prepare_show(name):
    assert re.fullmatch(r'kg_live[a-z0-9_]+',name) and not (WORLDDIR/name).exists()
    t=WORLDDIR/name/'datapacks'
    t.mkdir(parents=True)
    notes=read_notes()
    make(t/'kaguya.zip',notes)
    cells,signs=layout(notes)
    (SOURCE/'live.tsv').write_text(''.join('%d %d %d %s\n'%(*p,b) for p,b in sorted(cells.items(),key=lambda it:it[0][1])),encoding='utf8')
    (SOURCE/'live_setup.txt').write_text('\n'.join(rules+signs)+'\n',encoding='utf8')
    print('Stage',name,len(cells))
if __name__=='__main__':prepare_show(sys.argv[1])
