import java.io.*;
import java.nio.file.*;
import java.net.Proxy;
import java.util.*;
import java.util.concurrent.*;
import java.nio.charset.StandardCharsets;
import com.mojang.authlib.GameProfile;
import com.mojang.authlib.services.ServicesKeySet;
import com.mojang.serialization.Lifecycle;
import net.minecraft.*;
import net.minecraft.commands.*;
import net.minecraft.core.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.*;
import net.minecraft.resources.*;
import net.minecraft.server.*;
import net.minecraft.server.level.*;
import net.minecraft.server.level.progress.LoggingLevelLoadListener;
import net.minecraft.server.players.*;
import net.minecraft.server.notifications.*;
import net.minecraft.server.packs.repository.*;
import net.minecraft.server.permissions.*;
import net.minecraft.util.Util;
import net.minecraft.util.debugchart.*;
import net.minecraft.util.datafix.DataFixers;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.*;
import net.minecraft.world.level.dimension.LevelStem;
import net.minecraft.world.level.gamerules.GameRules;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.presets.*;
import net.minecraft.world.level.storage.*;
import net.minecraft.world.level.storage.LevelStorageSource.LevelStorageAccess;
import net.minecraft.world.level.storage.LevelDataAndDimensions.WorldDataAndGenSettings;

class BuildWorld {
    public static void main(String[] args){
        try{
            SharedConstants.tryDetectVersion();
            Bootstrap.bootStrap();
            Bootstrap.validate();
            Studio.process(args);
            System.exit(0);
        }catch(Throwable t){t.printStackTrace();System.exit(2);}
    }
}

/** Offline singleplayer level writer and test harness, using the installed MC engine.
 * Never opens a listening port, touches launcher accounts, or writes instance files.
 * Only operates on fresh folders or test copies below run/saves in this project.
 */
public final class Studio extends MinecraftServer{
    static String TITLE="KAGUYA  ·  辉夜月台  /  BlackY";
    static final Services LOCAL=new Services(null,ServicesKeySet.EMPTY,null,new UserNameToIdResolver(){
        public void add(NameAndId id){}
        public Optional<NameAndId> get(String n){return Optional.empty();}
        public Optional<NameAndId> get(UUID u){return Optional.empty();}
        public void resolveOfflineUsers(boolean b){}
        public void save(){}
    },new ProfileResolver(){
        public Optional<GameProfile> fetchByName(String s){return Optional.empty();}
        public Optional<GameProfile> fetchById(UUID u){return Optional.empty();}
    });
    static final LevelBasedPermissionSet FUNCTION=LevelBasedPermissionSet.GAMEMASTER;
    private final LocalSampleLogger samples=new LocalSampleLogger(4);
    int frame=-1,events=0;
    PrintWriter trace;
    Studio(LevelStorageAccess disk, PackRepository packs,WorldStem stem,boolean fresh){
        super(Thread.currentThread(),disk,packs,stem,
            fresh?Optional.of(new GameRules(FeatureFlags.DEFAULT_FLAGS)):Optional.empty(),
            Proxy.NO_PROXY,DataFixers.getDataFixer(),LOCAL,LoggingLevelLoadListener.forDedicatedServer(),
            false,new NotificationManager(),DEFAULT_MIN_REKEY_TIME_MS);
    }
    public boolean isDedicatedServer(){return false;}
    public boolean isHardcore(){return false;}
    public int getMaxPlayers(){return 1;}
    public boolean isPublished(){return false;}
    public boolean shouldRconBroadcast(){return false;}
    public boolean shouldInformAdmins(){return false;}
    public boolean useNativeTransport(){return false;}
    public boolean isSingleplayerOwner(NameAndId p){return true;}
    public boolean isTickTimeLoggingEnabled(){return false;}
    public int getRateLimitPacketsPerSecond(){return 0;}
    public int getCommandSpamThresholdSeconds(){return 0;}
    public int getChatSpamThresholdSeconds(){return 0;}
    protected SampleLogger getTickTimeLogger(){return samples;}
    public SystemReport fillServerSystemReport(SystemReport r){return r;}
    public LevelBasedPermissionSet operatorUserPermissions(){return LevelBasedPermissionSet.OWNER;}
    public LevelBasedPermissionSet getFunctionCompilationPermissions(){return FUNCTION;}
    public boolean initServer(){
        setPlayerList(new PlayerList(this,registries(),playerDataStorage,new EmptyNotificationService()){
            public void broadcast(Player except,double x,double y,double z,double dist,ResourceKey<Level> dimension,Packet<?> packet){
                if(packet instanceof ClientboundBlockEventPacket event && event.getBlock()==Blocks.NOTE_BLOCK){
                    BlockPos p=event.getPos();
                    BlockState state=overworld().getBlockState(p);
                    if(trace!=null)trace.println(frame+","+p.getX()+","+p.getY()+","+p.getZ()+","+state.getValue(NoteBlock.INSTRUMENT).getSerializedName()+","+state.getValue(NoteBlock.NOTE));
                    if(trace!=null&&listener!=null)
                        verify(listener.position().distanceToSqr(x,y,z)<dist*dist,"Sound out of range at "+p);
                    events++;
                }
                super.broadcast(except,x,y,z,dist,dimension,packet);
            }
        });
        getPlayerList().setViewDistance(3);
        getPlayerList().setSimulationDistance(3);
        loadLevel();
        return true;
    }
    static WorldLoader.DataLoadOutput<WorldDataAndGenSettings> data(WorldLoader.DataLoadContext ctx,LevelStorageAccess disk,boolean fresh) throws IOException{
        if(!fresh){
            var d=LevelStorageSource.getLevelDataAndDimensions(disk,disk.getUnfixedDataTagWithFallback(),ctx.dataConfiguration(),
                    ctx.datapackDimensions().lookupOrThrow(Registries.LEVEL_STEM),ctx.datapackWorldRegistries());
            return new WorldLoader.DataLoadOutput<>(d.worldDataAndGenSettings(),d.dimensions().dimensionsRegistryAccess());
        }
        var settings=new LevelSettings(TITLE,GameType.CREATIVE,new LevelSettings.DifficultySettings(Difficulty.PEACEFUL,false,false),true,ctx.dataConfiguration());
        var preset=ctx.datapackWorldRegistries().lookupOrThrow(Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value();
        var dims=preset.createWorldDimensions();
        var baked=dims.bake(new MappedRegistry<LevelStem>(Registries.LEVEL_STEM,Lifecycle.stable()).freeze());
        var wdata=new PrimaryLevelData(settings,baked.specialWorldProperty(),baked.lifecycle());
        var gen=new WorldGenSettings(new WorldOptions(16820270101L,false,false),dims);
        return new WorldLoader.DataLoadOutput<>(new WorldDataAndGenSettings(wdata,gen),baked.dimensionsRegistryAccess());
    }
    static void process(String[] args) throws Exception{
        String name=args[0];
        if(name.startsWith("kg_rail"))TITLE="KAGUYA  ·  红石长卷  /  BlackY";
        if(name.startsWith("kg_live"))TITLE="KAGUYA  ·  月下演奏会  /  BlackY";
        if(!name.matches("kg_[0-9a-z_]+"))throw new IOException("Use a project-local name");
        Path root=Path.of("saves").toAbsolutePath();
        var disk=LevelStorageSource.createDefault(root).validateAndCreateAccess(name);
        boolean fresh=!disk.hasWorldData();
        if(!fresh&&!args[1].equals("test"))throw new IOException("Refusing to overwrite an existing level");
        if(fresh&&args[1].equals("test"))throw new IOException("No test level");
        var packs=ServerPacksSource.createPackRepository(disk);
        packs.reload();
        var list=new ArrayList<String>();
        list.add("vanilla");
        for(String id:packs.getAvailableIds())if(id.startsWith("file/"))list.add(id);
        System.out.println("Enabled packs "+list);
        var conf=fresh?new WorldDataConfiguration(new DataPackConfig(list,List.of()),FeatureFlags.DEFAULT_FLAGS):
                LevelStorageSource.readDataConfig(disk.getUnfixedDataTagWithFallback());
        var cfg=new WorldLoader.InitConfig(new WorldLoader.PackConfig(packs,conf,false,fresh),Commands.CommandSelection.INTEGRATED,FUNCTION);
        WorldStem stem=Util.blockUntilDone((Executor ex)->WorldLoader.load(cfg,ctx->{
            try{return data(ctx,disk,fresh);}catch(IOException ioe){throw new UncheckedIOException(ioe);}
        },WorldStem::new,Util.backgroundExecutor(),ex)).get();
        var world=new Studio(disk,packs,stem,fresh);
        try{
            world.initServer();
            world.use(args,fresh);
        }finally{
            if(world.trace!=null)world.trace.close();
            world.stopServer();
        }
        System.out.println("DONE "+name+" "+world.events+" physical note events");
    }
    void cmd(String command){
        getCommands().performPrefixedCommand(createCommandSourceStack(),command);
    }
    // The offline harness has no wall-clock frame deadline. Drain asynchronous
    // chunk and entity load callbacks between calls to tickServer().
    @Override protected boolean shouldRun(TickTask task){return true;}
    void step(){
        tickServer(()->true);
        // A GameTest mock does not send client movement. Use the same chunk
        // tracking call the local play listener makes for its current position.
        if(listener!=null)overworld().getChunkSource().move(listener);
        runAllTasks();
        for(var s:getAllLevels()){
            var source=s.getChunkSource();
            while(source.pollTask()){}
        }
        frame++;
    }
    int score(String name){
        var b=getScoreboard();
        var obj=Objects.requireNonNull(b.getObjective("kg"));
        return Objects.requireNonNull(b.getPlayerScoreInfo(net.minecraft.world.scores.ScoreHolder.forNameOnly("#"+name),obj)).value();
    }
    void verify(boolean ok,String msg){
        if(!ok)throw new AssertionError(msg+" frame="+frame);
    }
    void press(int x){
        var at=TITLE.contains("月下演奏会")?new BlockPos(x,75,7):new BlockPos(x,68,-3);
        var b=overworld().getBlockState(at);
        var btn=(ButtonBlock)b.getBlock();
        verify(!b.getValue(ButtonBlock.POWERED),"Button not ready");
        btn.press(b,overworld(),at,null);
    }
    void advance(int ticks){
        for(int i=0;i<ticks;i++)step();
    }
    void build() throws Exception{
        var level=overworld();
        Map<String,BlockState> states=new HashMap<>();
        var lookup=level.registryAccess().lookupOrThrow(Registries.BLOCK);
        boolean live=TITLE.contains("月下演奏会");
        var lines=Files.readAllLines(Path.of(live?"live.tsv":"stage.tsv"));
        for(String line:lines){
            var v=line.split(" ");
            if(!states.containsKey(v[3])){
                var b=net.minecraft.commands.arguments.blocks.BlockStateParser.parseForBlock(lookup,"minecraft:"+v[3],false);
                states.put(v[3],b.blockState());
            }
        }
        for(String line:lines){
            var v=line.split(" ");
            var pos=new BlockPos(Integer.parseInt(v[0]),Integer.parseInt(v[1]),Integer.parseInt(v[2]));
            var b=states.get(v[3]);
            level.setBlock(pos,b,Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS);
        }
        System.out.println("Built "+lines.size()+" blocks ("+states.size()+" states)");
        for(String command:Files.readAllLines(Path.of(live?"live_setup.txt":"setup.txt")))if(!command.isBlank())cmd(command);
        setRespawnData(LevelData.RespawnData.of(Level.OVERWORLD,live?new BlockPos(0,74,10):new BlockPos(0,67,0),180f,live?9.35f:1f));
        advance(38);
    }
    void runTests(String scenario,int count) throws Exception{
        var l=overworld();
        trace=new PrintWriter(Files.newBufferedWriter(Path.of(scenario+".csv")));
        frame=0;events=0;
        press(scenario.endsWith("_solo")?-1:0);
        advance(count);
        System.out.println("PLAYBACK "+scenario+" frames="+frame+" emitted="+events+" running="+score("run")+" position="+score("pos"));
        trace.close();trace=null;
        if(count>=5110)verify(score("run")==0&&score("pos")==0,"No automatic stop");
        else cmd("function kaguya:stop");
        advance(30);
    }
    void checks(String name)throws Exception{
        var l=overworld();
        press(-2);
        advance(4);
        verify(score("btn_menu")==1&&score("run")==0,"Menu");
        advance(24);
        verify(score("btn_menu")==0,"Menu button didn't release");
        press(0);
        advance(107);
        verify(score("run")==1&&score("pos")==107,"Play button");
        press(1);
        advance(34);
        verify(score("run")==2&&score("pos")==107,"Pause");
        int before=events;
        advance(43);
        verify(events==before,"Notes while paused");
        press(1);
        advance(38);
        verify(score("run")==1&&score("pos")==145,"Resume");
        press(2);
        advance(30);
        verify(score("run")==0&&score("pos")==0,"Stop");
        System.out.println("PASS menu, play, pause, resume, stop.");
        try(var jumps=new PrintWriter(Files.newBufferedWriter(Path.of(name+"_jumps.csv")))){
            for(String line:Files.readAllLines(Path.of("parts.txt"))){
                var v=line.split(" ");
                cmd("function kaguya:part/"+v[0]);
                int m=Integer.parseInt(v[1]);
                verify(score("pos")==m&&score("run")==1,"Bad seek to "+m);
                events=0;
                advance(29);
                jumps.println(v[0]+","+m+","+events);
                verify(score("pos")==m+29,"Not advancing");
                cmd("function kaguya:stop");
                advance(6);
            }
        }
        System.out.println("PASS chapter selection.");
    }
    ServerPlayer listener;
void verifyHome(){
        verify(score("run")==0 && score("pos")==0,"Not reset");
        verify(!listener.isSpectator()&&listener.getCamera()==listener,"Camera still attached");
        verify(listener.position().distanceToSqr(.5,74,10.5)<.001,"Return position "+listener.position());
        for(var e:overworld().getAllEntities())if(!e.isRemoved())
            verify(!e.entityTags().contains("kg.beam")&&!e.entityTags().contains("kg.rig")&&!e.entityTags().contains("kg.key"),"Leftover "+e);
    }
    void performance(String name,int button,int start,int count) throws Exception{
        if(button>=-2)press(button);
        advance(60);
        verify(score("run")==1 && score("pos")==start && score("wait")==0,"Pre-roll error "+score("pos")+"/"+score("wait"));
        int keys=0;
        for(var e:overworld().getAllEntities())if(!e.isRemoved()&&e.entityTags().contains("kg.key"))keys++;
        verify(keys==47,"Piano setup "+keys);
        frame=start;events=0;
        trace=new PrintWriter(Files.newBufferedWriter(Path.of(name+".csv")));
        int switches=0, prev=-1, peak=0;
        try(var cameras=new PrintWriter(Files.newBufferedWriter(Path.of(name+"_lens.csv")))){
            for(int t=start;t<start+count;t++){
                var eye=listener.getCamera();
                verify(listener.isSpectator()&&eye.entityTags().contains("kg.rig"),"Missing camera "+eye);
                step();
                if(score("run")==1&&t<5109){
                    eye=listener.getCamera();
                    if(eye.getId()!=prev){switches++;prev=eye.getId();}
                    cameras.println(t+","+eye.getX()+","+eye.getY()+","+eye.getZ()+","+eye.getYRot()+","+eye.getXRot());
                    int n=0;
                    for(var e:overworld().getAllEntities())if(!e.isRemoved()&&e.entityTags().contains("kg.beam"))n++;
                    peak=Math.max(peak,n);
                    verify(n<32,"Leaking beams "+n);
                }
            }
        }
        trace.close();trace=null;
        System.out.println("CONCERT "+name+" notes="+events+" shots="+switches+" max_beams="+peak);
        if(start+count==5110){
            verifyHome();
            verify(switches==(button==1?1:start==0?29:8),"Shot count "+switches);
        }else{
            cmd("function kaguya:stop");advance(4);verifyHome();
        }
        advance(23);
    }
    void concertTests(String name,int total) throws Exception {
        verifyHome();
        press(-2);
        advance(26);
        verifyHome();
        press(0);advance(110);
        verify(listener.isSpectator()&&score("pos")==50,"Test start");
        listener.setLastClientInput(new net.minecraft.world.entity.player.Input(false,false,false,false,false,true,false));
        step();
        listener.setLastClientInput(net.minecraft.world.entity.player.Input.EMPTY);
        advance(26);
        verifyHome();
        System.out.println("PASS Shift exit, camera clean-up and button release");
        performance(name+"_short",-1,3909,1201);
        performance(name+"_full",0,0,total);
        performance(name+"_solo",2,0,total);
        performance(name+"_fixed",1,0,total);
        try(var f=new PrintWriter(Files.newBufferedWriter(Path.of(name+"_jumps.csv")))){
            for(String line:Files.readAllLines(Path.of("parts.txt"))){
                var p=line.split(" ");
                cmd("function kaguya:part/"+p[0]);
                int t=Integer.parseInt(p[1]);
                advance(60);
                verify(score("pos")==t&&listener.getCamera()!=listener,"Seek "+t);
                events=0;
                advance(29);
                f.println(p[0]+","+t+","+events);
                cmd("function kaguya:stop");advance(4);
                verifyHome();
            }
        }
        cmd("function kaguya:repeat");
        advance(61);
        verify(score("loop")==1&&score("pos")==1,"loop armed");
        cmd("scoreboard players set #pos kg 5108");
        advance(64);
        verify(score("loop")==1&&score("pos")==2&&listener.getCamera()!=listener,"loop restart "+score("pos"));
        cmd("function kaguya:stop");advance(5);verifyHome();
        System.out.println("PASS all buttons, 18 chapter jumps, repeat restart and clean-up");
    }
    ServerPlayer addTestPlayer(){
        // GameTestHelper's mock hardcodes creative mode, which prevents spectating.
        // Keep GameTest's embedded (in-memory) transport with a regular ServerPlayer.
        var cookie=net.minecraft.server.network.CommonListenerCookie.createInitial(
            new GameProfile(UUID.randomUUID(),"concert-test"),false);
        listener=new ServerPlayer(this,overworld(),cookie.gameProfile(),cookie.clientInformation());
        var connection=new net.minecraft.network.Connection(net.minecraft.network.protocol.PacketFlow.SERVERBOUND);
        new io.netty.channel.embedded.EmbeddedChannel(connection);
        getPlayerList().placeNewPlayer(connection,listener,cookie);
        advance(24);
        System.out.println("GAMETEST player "+listener.position()+" yaw "+listener.getYRot()+" pitch "+listener.getXRot());
        verify(listener.entityTags().contains("kg.welcome")||listener.entityTags().contains("scroll.ready"),"No welcome for player");
        return listener;
    }
    void stripe(int z,boolean force){
        var l=overworld();
        for(int x=-2;x<=1;x++){
            l.setChunkForced(x,z,force);
            if(force)l.getChunk(x,z);
        }
    }
    boolean ready(int row){
        for(int x=-2;x<=1;x++)if(!overworld().isPositionTickingWithEntitiesLoaded(ChunkPos.pack(x,row)))return false;
        return true;
    }
    void railBuild() throws Exception{
        var level=overworld();
        Map<String,BlockState> states=new HashMap<>();
        var lookup=level.registryAccess().lookupOrThrow(Registries.BLOCK);
        int last=Integer.MAX_VALUE,num=0;
        try(var reader=Files.newBufferedReader(Path.of("rail.tsv"))){
            String line;
            while((line=reader.readLine())!=null){
                var v=line.split(" ");
                var state=states.get(v[3]);
                if(state==null){
                    state=net.minecraft.commands.arguments.blocks.BlockStateParser.parseForBlock(lookup,"minecraft:"+v[3],false).blockState();
                    states.put(v[3],state);
                }
                var pos=new BlockPos(Integer.parseInt(v[0]),Integer.parseInt(v[1]),Integer.parseInt(v[2]));
                int row=pos.getZ()>>4;
                if(row!=last){
                    last=row;
                    stripe(row,true);
                    if(row<=-8)stripe(row+8,false);
                    advance(3);
                    if(row%32==0){
                        System.out.println("BUILD "+row+" blocks="+num);
                        if(row<-16)level.getChunkSource().save(false);
                    }
                }
                level.setBlock(pos,state,Block.UPDATE_CLIENTS|Block.UPDATE_KNOWN_SHAPE|Block.UPDATE_SUPPRESS_DROPS);
                num++;
            }
        }
        for(int row=last;row<=Math.min(0,last+8);row++)stripe(row,false);
        System.out.println("Completed "+num+" blocks with "+states.size()+" states.");
    }
    void railway(String[] args,boolean fresh) throws Exception{
        int n=args.length>2?Integer.parseInt(args[2]):5200;
        var l=overworld();
        if(fresh)railBuild();
        for(int row=1;row>=-5;row--)stripe(row,true);
        advance(15);
        for(int row=1;row>=-5;row--){
            for(int k=0;k<500&&!ready(row);k++){step();Thread.sleep(2);}
            verify(ready(row),"Unloaded starter chunk row "+row);
        }
        if(fresh){
            for(String c:Files.readAllLines(Path.of("rail_setup.txt")))if(!c.isBlank())cmd(c);
            setRespawnData(LevelData.RespawnData.of(Level.OVERWORLD,new BlockPos(0,66,3),180f,24f));
            advance(28);
        }else{
            boolean playerOnly=args.length>3&&args[3].equals("native");
            if(playerOnly||args.length>3&&args[3].equals("listener"))addTestPlayer();
            if(playerOnly){for(int batch=1;batch>=-5;batch--)stripe(batch,false);advance(45);}
            frame=0;
            events=0;
            trace=new PrintWriter(Files.newBufferedWriter(Path.of(args[0]+"_rail.csv")));
            BlockPos at=new BlockPos(0,66,0);
            var b=l.getBlockState(at);
            System.out.println("Trigger "+b);
            ((ButtonBlock)b.getBlock()).press(b,l,at,null);
            int centre=0;
            for(int i=0;i<n;i++){
                int target=-(Math.min(i,4956)/16);
                if(target!=centre){
                    centre=target;
                    if(!playerOnly){stripe(centre-5,true);stripe(centre+3,false);}
                    l.getChunkSource().getLightEngine().tryScheduleUpdate();
                }
                for(int retries=0;retries<2000&&i<5136&&(!ready(centre)||!ready(centre-1));retries++){
                    runAllTasks();while(l.getChunkSource().pollTask()){}
                    l.getEntityManager().processPendingLoads();
                    l.getChunkSource().getLightEngine().tryScheduleUpdate();
                    if(retries%10==0)l.getChunkSource().tick(()->true,false);
                    if(retries==120||retries==1950)for(int xx=-2;xx<=1;xx++){
                        long ky=ChunkPos.pack(xx,centre);
                        System.out.println("WAIT "+retries+" for "+xx+" "+centre+" range="+l.shouldTickBlocksAt(ky)+" entities="+l.areEntitiesLoaded(ky)+" ticking="+l.getChunkSource().isPositionTicking(ky)+" "+l.getChunkSource().getChunkDebugData(new ChunkPos(xx,centre)));
                    }
                    Thread.sleep(1);
                }
                if(i<5136)verify(ready(centre)&&ready(centre-1),"Unloaded active chunk at "+centre);
                step();
                if(i>=7&&i<=18){
                    String status="Tick "+i;
                    for(int x:new int[]{-9,10}){
                        var st=l.getBlockState(new BlockPos(x,66,0));
                        status+=" "+x+" sensor="+l.getBestNeighborSignal(new BlockPos(x,66,-1))+" wire="+l.getBestNeighborSignal(new BlockPos(x,66,-4));
                    }
                    System.out.println(status);
                }
                if(i%512==0)System.out.println("MOVE "+i+" actual note events "+events+" camera "+score("view"));
                if(i>=12&&i<Math.min(n-60,4956)){
                    verify(score("view")==14-i,"Misaligned camera");
                    var data=getCommandStorage().get(Identifier.parse("scroll:live")).getCompoundOrEmpty("camera");
                    verify(data.getIntOr("z",999999)==14-i,"Camera command");
                }
                if(listener!=null&&i>=12&&i<Math.min(n-60,4956))
                    verify(listener.position().distanceToSqr(.5,77,14.5-i)<.001,"Listener position "+listener.position());
                if(i==5136){
                    verify(score("run")==0&&score("clock")==0,"No return");
                    if(listener!=null)verify(listener.position().distanceToSqr(.5,66,3.5)<.001,"Not home "+listener.position());
                }
            }
            for(int row=centre+2;row>=centre-5;row--)stripe(row,false);
            System.out.println("PHYSICAL "+events+" notes in "+n+" frames");
        }
        if(fresh)for(int row=1;row>=-5;row--)stripe(row,false);
        advance(5);
        saveEverything(true,true,true);
    }
    void use(String[] args,boolean fresh) throws Exception{
        if(args[0].startsWith("kg_rail")){railway(args,fresh);return;}
        var level=overworld();
        var name=args[0];
        int total=args.length>2?Integer.parseInt(args[2]):5120;
        System.out.println("Spawn "+getRespawnData()+" type "+level.getChunkSource().getGenerator());
        // Tickets are used only during the offline test. No force-loaded chunks are left.
        for(int x=-1;x<=0;x++)for(int z=-2;z<=0;z++){
            level.setChunkForced(x,z,true);
            level.getChunk(x,z);
        }
        advance(16);
        for(int x=-1;x<=0;x++)for(int z=-2;z<=0;z++){
            long k=ChunkPos.pack(x,z);
            for(int i=0;i<300 && !level.isPositionTickingWithEntitiesLoaded(k);i++){step();Thread.sleep(2);}
            System.out.println("Ticking "+x+" "+z+" "+level.shouldTickBlocksAt(k)+" "+level.isPositionTickingWithEntitiesLoaded(k));
        }
        if(fresh)build();
        verify(score("pos")==0&&score("run")==0,"Unexpected initial state");
        verify(getRespawnData().pos().equals(name.startsWith("kg_live")?new BlockPos(0,74,10):new BlockPos(0,67,0)),"Spawn");
        cmd(name.startsWith("kg_live")?"data get block 0 74 8 front_text":"data get block 0 67 -2 front_text");
        cmd("time query gametime");
        if(!fresh){
            if(args.length>3){
                addTestPlayer();
                if(args[3].equals("native")){
                    for(int x=-1;x<=0;x++)for(int z=-2;z<=0;z++)level.setChunkForced(x,z,false);
                    advance(45);
                }
            }
            if(name.startsWith("kg_live"))concertTests(name,total);
            else{
                runTests(name+"_full",total);
                runTests(name+"_solo",total);
                checks(name);
            }
        }
        for(int x=-1;x<=0;x++)for(int z=-2;z<=0;z++)level.setChunkForced(x,z,false);
        advance(8);
        saveEverything(true,true,true);
    }
}
