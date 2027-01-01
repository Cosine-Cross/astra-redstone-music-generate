"""Generate a vanilla datapack. It only switches redstone blocks and UI.
No streamed song, no custom audio assets, no sound playback commands.
"""
from keyboard import *
import zipfile, sys, shutil
J=lambda obj:json.dumps(obj,ensure_ascii=False,separators=(',',':'))
GOLD='#FFE0A1';CYAN='#8BE5E3';PINK='#FFBFD3';FOG='#C5D0E7';INK='#596381'
def label(s,c=GOLD,action='',bold=False):
    a=dict(text=s,color=c)
    if action:a['click_event']=dict(action='run_command',command='/function kaguya:'+action)
    if bold:a['bold']=True
    return a
def tm(s):
    v=int(s)
    return '%d:%02d'%(v//60,v%60)
def line(s,c=GOLD):return 'title @a actionbar '+J(label(s,c))
def atbar(b):return round(bt(b)*20) if b else 0
buttons=[
(-2,'menu','点 歌','MENU','amethyst_block','polished_blackstone_button','pink'),
(-1,'solo','主旋律','SOLO','diamond_block','polished_blackstone_button','light_blue'),
(0,'play','全 曲','PLAY','gold_block','polished_blackstone_button','yellow'),
(1,'pause','暂停/续','PAUSE','emerald_block','polished_blackstone_button','lime'),
(2,'stop','停 止','STOP','red_concrete','stone_button','red')]
rules=[
'gamerule minecraft:advance_weather false',
'gamerule minecraft:advance_time false',
'gamerule minecraft:spawn_mobs false',
'gamerule minecraft:spawn_wandering_traders false',
'gamerule minecraft:locator_bar false',
'gamerule minecraft:weather_cycle false',
'gamerule minecraft:respawn_radius 0',
'gamerule minecraft:random_tick_speed 0',
'gamerule minecraft:send_command_feedback false',
'gamerule minecraft:command_block_output false',
'gamerule minecraft:announce_advancements false',
'gamerule minecraft:show_advancement_messages false',
'gamerule minecraft:log_admin_commands false',
'weather clear',
'time set midnight'
]
rules=[s for s in rules if not any(k in s for k in (':weather_cycle',':announce_advancements'))]
def makepack(path,data):
    files={}
    def add(f,s):
        assert f not in files
        files[f]=s
    def fn(name,s):
        ss=s if type(s)==str else '\n'.join(s)
        assert 'playsound' not in ss and 'schedule ' not in ss
        add('data/kaguya/function/'+name+'.mcfunction',ss+'\n')
    add('pack.mcmeta',J({'pack':{'description':'KAGUYA  /  BlackY    ·    红石音符盒    168 BPM','min_format':[129,0],'max_format':[129,0]}}))
    for k in ['load','tick']:add(f'data/minecraft/tags/function/{k}.json',J(dict(values=['kaguya:'+k])))
    maximum=round(duration*20)
    # No chunk edits outside the constructed stage. Buttons work in vanilla singleplayer.
    load=['scoreboard objectives add kg dummy','bossbar add kaguya:clock '+J(label('KAGUYA  /  BlackY')),
          'bossbar set kaguya:clock color yellow',f'bossbar set kaguya:clock max {maximum}',
          'function kaguya:reset','tag @a remove kg.welcome']
    tick=['execute as @a[tag=!kg.welcome] at @s run function kaguya:welcome']
    for x,name,cn,en,base,button,color in buttons:
        test=f'block {x} 68 -3 minecraft:{button}[powered=true]'
        load.append(f'scoreboard players set #btn_{name} kg 0')
        tick.extend([f'execute if {test} if score #btn_{name} kg matches 0 run function kaguya:{name}',
                     f'execute store success score #btn_{name} kg if {test}'])
    tick.append('execute if score #run kg matches 1 run function kaguya:advance')
    fn('load',load)
    fn('tick',tick)
    fn('reset',['scoreboard players set #pos kg 0','scoreboard players set #run kg 0',
                'scoreboard players set #solo kg 0','bossbar set kaguya:clock visible false',
                'bossbar set kaguya:clock value 0'])
    fn('seat',['tp @s 0.5 67 0.5 180 1'])
    msg=[label('  KAGUYA  ',GOLD,'',True),label('  BlackY   /   168 BPM  ·  4:15',FOG)]
    row=[label('  ▶ 全曲    ',GOLD,'play'),label('♪ 主旋律    ',CYAN,'solo'),label('暂停/继续    ','#A8EDBB','pause'),
         label('停止    ','#FFA390','stop'),label('选段    ',PINK,'menu'),label('回到听音位',FOG,'seat')]
    fn('welcome',['tag @s add kg.welcome','function kaguya:seat','tellraw @s '+J(msg),'tellraw @s '+J(row),
                  'tellraw @s '+J(label('  右击金色台座上的按钮开始。按 T 后也可点选上方文字。',FOG)),
                  'title @s actionbar '+J(label('向下看  ·  右击金色台座的按钮播放全曲',GOLD))])
    menu=['tellraw @a '+J([label('  KAGUYA    /    ',GOLD),label('按 T 点选章节  ·  沿用当前声部',PINK)])]
    for i in range(0,len(chapters),3):
        opts=[]
        for j,(b,title) in enumerate(chapters[i:i+3]):
            opts.append(label('  '+tm(atbar(b)/20)+' '+title+'   ',[GOLD,FOG,CYAN][j],f'part/{b:03d}'))
        menu.append('tellraw @a '+J(opts))
    menu+=['tellraw @a '+J(row),line('按 T  ·  点选聊天栏中的章节',PINK)]
    fn('menu',menu)
    fn('start',['scoreboard players set #run kg 1','bossbar set kaguya:clock players @a','bossbar set kaguya:clock visible true',
         'execute store result bossbar kaguya:clock value run scoreboard players get #pos kg',
         'execute if score #solo kg matches 0 run bossbar set kaguya:clock color yellow',
         'execute if score #solo kg matches 1 run bossbar set kaguya:clock color blue',
         'execute if score #solo kg matches 0 run bossbar set kaguya:clock name '+J(label('KAGUYA    /    BlackY    ·    全曲    168 BPM',GOLD)),
         'execute if score #solo kg matches 1 run bossbar set kaguya:clock name '+J(label('KAGUYA    /    BlackY    ·    主旋律    168 BPM',CYAN))])
    for b,_ in chapters:fn(f'part/{b:03d}',[f'scoreboard players set #pos kg {atbar(b)}','function kaguya:start'])
    for i,name in enumerate(['play','solo']):fn(name,[f'scoreboard players set #solo kg {i}','function kaguya:part/000'])
    fn('pause',['scoreboard players operation #prev kg = #run kg',
        'execute if score #prev kg matches 1 run scoreboard players set #run kg 2',
        'execute if score #prev kg matches 1 run bossbar set kaguya:clock name '+J(label('Ⅱ    暂停    /    再按绿色按钮继续',PINK)),
        'execute if score #prev kg matches 2 run function kaguya:start',
        'execute if score #prev kg matches 0 run '+line('金色按钮播放全曲  ·  浅蓝按钮播放主旋律')])
    fn('stop',['function kaguya:reset',line('■    已停止',PINK)])
    fn('end',['function kaguya:reset',line('KAGUYA    /    BlackY     ·     终')])
    # Group by absolute game tick. A tile is powered and released during the same tick.
    # The engine enqueues a real note block event. Its indicator lamp stays on for 4 ticks.
    cmds=defaultdict(list)
    for tick,tile,e in events(data):
        loc='%d %d %d'%tile.power
        for v in ['redstone_block','air']:
            switch='setblock '+loc+' minecraft:'+v
            cmds[tick].append(('' if tile.part=='lead' else 'execute if score #solo kg matches 0 run ')+switch)
    for tick in sorted(set(range(0,maximum,20)).union(atbar(b) for b,_ in chapters)):
        b,labeltext=next((b,t) for b,t in reversed(chapters) if atbar(b)<=tick)
        s=tm(tick/20)+'   /   '+tm(duration)+'     ·     '+labeltext
        cmds[tick].append(line(s,CYAN if b in (51,121,130,138) else GOLD))
    # A sparse two-level dispatch tree. Very few commands run per game tick.
    pages=defaultdict(list)
    for t in sorted(cmds):
        fn(f'n/{t}',cmds[t])
        pages[t//32].append(f'execute if score #pos kg matches {t} run function kaguya:n/{t}')
    groups=defaultdict(list)
    for idx,c in pages.items():
        fn(f'p/{idx}',c)
        groups[idx//16].append(f'execute if score #pos kg matches {idx*32}..{idx*32+31} run function kaguya:p/{idx}')
    advance=[]
    for idx,c in groups.items():
        fn(f'g/{idx}',c)
        advance.append(f'execute if score #pos kg matches {idx*512}..{idx*512+511} run function kaguya:g/{idx}')
    advance+=['scoreboard players add #pos kg 1','execute store result bossbar kaguya:clock value run scoreboard players get #pos kg',
              f'execute if score #pos kg matches {maximum}.. run function kaguya:end']
    fn('advance',advance)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as f:
        for k,a in sorted(files.items()):
            z=zipfile.ZipInfo(k,date_time=(2026,12,30,16,8,0));z.compress_type=zipfile.ZIP_DEFLATED
            f.writestr(z,a.encode('utf8'))
    print(len(files),'files',len(cmds),'active ticks',path.stat().st_size)
def prepare(name,data):
    t=WORLDDIR/name
    assert re.fullmatch(r'kg_[a-z0-9_]+',name) and not t.exists()
    (t/'datapacks').mkdir(parents=True)
    makepack(t/'datapacks'/'kaguya.zip',data)
def copy_test(name,check):
    assert re.fullmatch(r'kg_[a-z0-9_]+',check)
    assert (WORLDDIR/name/'level.dat').exists()
    shutil.copytree(WORLDDIR/name,WORLDDIR/check,ignore=shutil.ignore_patterns('session.lock','*.dat_old'))
if __name__=='__main__':
    if len(sys.argv)==3:copy_test(sys.argv[1],sys.argv[2])
    elif len(sys.argv)==2:prepare(sys.argv[1],read_notes())
