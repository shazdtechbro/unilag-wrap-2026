exec(open(globals().get('PPD','/home/claude/pp/')+'room.py').read())
# every scene: build(kind of spot) -> sets the stage, returns actors [(who, movement, start frame, position, heading, lift)] ; who 'hero' is the chosen student
def lecture(full=False,night=False):
    shell(8.2,8.6,3.3,'#ead9a6','#6f3127',wins=[(1.4,1.7),(3.7,1.7),(6.0,1.7)]); bb=mat('board','#1f3a2e',.7); box(-.4,-.01,1.05,3.6,.05,1.3,mat('bf','#6b4a2c',.6)); box(-.4,-.045,1.1,3.46,.02,1.2,bb)
    ch=mat('chalk','#dfe5df',.9); text('GST 107',-1.0,-.06,1.86,.24,ch); text('8:00 a.m.  Be punctual',-.75,-.06,1.55,.15,ch); asset('wall_clock',2.6,-.03,2.35,PI)
    for x in(-2.4,1.2): 
        for y in(-2.6,-5.8): asset('ceiling_fan',x,y,3.3-.52,.4)
    for r in range(4):
        for c in range(5): X=-2.75+c*1.32+(R_.random()-.5)*.08; Y=-2.2-r*1.45+(R_.random()-.5)*.08; asset('SchoolDesk_01',X,Y,0,PI+(R_.random()-.5)*.09); asset('SchoolChair_01',X,Y-.55,0,PI+(R_.random()-.5)*.2)
    W=mat('wall'); D=mat('dado'); box(0,-8.66,0,8.2,.12,1.15,D,bev=0); box(0,-8.66,1.15,8.2,.12,2.15,W,bev=0); box(-2.7,-8.585,0,1.0,.05,2.15,mat('door','#5d3a22',.5),bev=.01); box(-2.7,-8.55,0,.92,.02,2.08,mat('door2',tex='wood_table_001',sc_=.8,mul='#8a5a35'),bev=0); [box(x,-8.58,z,w,.012,h,mat('n%d'%i,c,.9),bev=0) for i,(x,z,w,h,c) in enumerate(((-.7,1.45,.42,.58,'#f3efe2'),(-.2,1.5,.36,.5,'#f0d26a'),(.35,1.42,.45,.62,'#eef2f4'),(1.05,1.5,.5,.36,'#e58c6b'),(2.5,1.4,1.1,.75,'#2d5a43')))]
def class_empty():
    fresh(); lecture(); sky((.62,.80,1),1.3); sun(200,34,5.5); area((-3.6,-4,2.0),(1,-4,1),4.5,150,(.85,.93,1),1.3); area((1.9,-.7,2.5),(-.4,-3.6,1.2),1.8,95,(1,.95,.86)); area((2,-8.2,2.9),(0,-5,1),3,50,(1,.93,.82)); setup(.6)
    look((.95,-1.35,1.50),(-.30,-4.2,1.06),25,4,(-.05,-3.3,1.4)); return [('hero','idle_scratch_head_01',10,(-.12,-3.38,0),70,0)]
def class_sleep():
    fresh(); lecture(); sky((.62,.80,1),1.3); sun(200,34,5.5); area((-3.6,-4,2.0),(1,-4,1),4.5,150,(.85,.93,1),1.3); area((1.5,-.6,2.7),(0,-3,1),2.4,70,(1,.93,.82)); setup(.55)
    look((.78,-.75,1.46),(-.06,-3.1,.92),30,2.8,(-.11,-2.7,1.1)); S=lambda c,r:(-2.75+c*1.32,-2.2-r*1.45-.50,0); return [('hero','sit_table_idle_yawn',70,S(2,0),90,0),('F05','sit_table_idle_neutral_01',30,S(3,0),92,0),('M17','sit_table_idle_scratch_head',5,S(1,0),88,0),('F11','sit_table_gestic_thoughtful',20,S(2,1),90,0),('M08','sit_table_idle_look_around',15,S(3,1),90,0),('M04b','sit_table_idle_relaxed_01',45,S(1,1),90,0)]
def read_night():
    fresh(); shell(4.2,4.2,2.9,'#d9cfa8','#3f5a49',wins=[(1.5,1.3)]); sky((.05,.09,.20),.6); box(0,-.52,.72,1.5,.62,.04,mat('dt',tex='wood_table_001',sc_=.9,r=.45)); [box(sx*.68,-.52+sy*.25,0,.05,.05,.72,mat('dl','#5a3f28',.6)) for sx in(-1,1) for sy in(-1,1)]
    asset('book_encyclopedia_set_01',-.62,-.36,.76,.1,.95); asset('binder_notebook',.02,-.62,.76,PI,1,pick='binder_notebook'); [box(.42,-.42,.76+i*.035,.21,.28,.034,mat('b%d'%i,c,.7),.1*i,bev=.004) for i,c in enumerate(('#8a2f27','#24507a','#d3a12c','#3d6b45'))]; lathe(.60,-.70,.76,[(0,0),(.035,0),(.042,.09),(.038,.09),(.03,.006),(0,.006)],mat('mug','#c8452e',.3)); asset('desk_lamp_arm_01',-.30,-.26,.76,PI*.95,.9,pick='desk_lamp'); bulb((-.17,-.50,1.20),16,(1,.74,.44),.05); area((-1.9,-1.4,1.9),(0,-.8,1),1.2,16,(.45,.6,1)); asset('wooden_bookshelf_worn',-1.05,-3.9,0,0); box(0,-4.26,0,4.2,.12,1.15,mat('dado'),bev=0); box(0,-4.26,1.15,4.2,.12,1.75,mat('wall'),bev=0); area((1.6,-3.8,2.4),(0,-1,1),1.5,10,(1,.7,.45)); asset('SchoolChair_01',0,-1.08,0,PI); setup(.95)
    box(.62,-4.19,1.52,1.0,.01,.62,mat('pap','#f5efdc',.9),bev=0); text('EXAM IN',.62,-4.18,1.88,.17,mat('ink','#a3261c',.8),PI); text('3 DAYS',.62,-4.18,1.64,.20,mat('ink'),PI)
    look((.98,-.10,1.66),(-.03,-1.12,1.02),23,2.4,(0,-1.0,1.2)); return [('hero','sit_table_idle_scratch_head',8,(0,-1.02,0),90,0)]
def hang(x,y,z,c,i):
    m=mat('cl'+c,tex='denim_fabric',sc_=2,mul=c,r=.95); k=i%3
    if k==0: P=[(-.10,0),(-.045,-.035),(.045,-.035),(.10,0),(.27,-.12),(.21,-.235),(.145,-.19),(.15,-.60),(-.15,-.60),(-.145,-.19),(-.21,-.235),(-.27,-.12)]
    elif k==1: P=[(-.15,0),(.15,0),(.17,-.74),(.03,-.75),(0,-.22),(-.03,-.75),(-.17,-.74)]
    else: P=[(-.19,0),(.19,0),(.18,-.55),(.06,-.565),(-.07,-.55),(-.185,-.56)]
    n=len(P); V=[(a,.018*math.sin(a*17+b*9+i)*(.3-b*1.6)+s*.004,b) for s in(-1,1) for a,b in P]; o=add(V,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)],m); o.location=(x,y,z); o.rotation_euler=(0,0,.12*math.sin(i*2.3)); [box(x+q*.09,y,z-.015,.012,.02,.05,mat('peg','#e2b23a',.6),bev=0) for q in(-1,1)]
def hostel(night=False,light=True):
    shell(4.0,5.4,2.9,'#e6d49c','#7a3a30',floor='concrete_floor_worn_001',wins=[(2.4,1.5)]); bunk(-1.42,-1.2,PI/2,('#b8442e','#2f6f8a')); bunk(1.42,-1.15,PI/2,('#e0a02c','#4b7a45')); bunk(1.42,-3.5,PI/2,('#4a5f9a','#a8463a')); asset('ceiling_fan',0,-2.3,2.38,.6)
    bucket(-.72,-.34,'#2b69a8'); bucket(-.36,-.30,'#c8372d'); slippers(-.62,-2.35,.5); slippers(.72,-2.5,-.3,'#2a4f86'); bag(.62,-.32,0,'#22324d',.2); bag(-1.35,-.62,.60,'#6a2b2b',.3); asset('pot_enamel_01',.20,-.34,0,.5,1.35); asset('plastic_jerrycan',.40,-.70,0,.4,.95); asset('cardboard_box_01',-1.72,-2.6,0,1.4); rod((-1.95,-.35,2.28),(1.95,-.30,2.24),.004,mat('rope','#dcd5c0',.9))
    for i,(x,c) in enumerate(((-1.2,'#d8d3c4'),(-.74,'#8a2f3a'),(-.25,'#23466f'),(.30,'#e2b23a'),(.85,'#3f7a55'),(1.3,'#efe9dc'))): hang(x,-.335,2.24,c,i)
    text('NO LIGHT',9,9,9,.1,mat('x'))
def hostel_search():
    fresh(); hostel(); sky((.62,.80,1),1.2); sun(196,30,6); area((-1.75,-2.4,1.75),(1,-2.2,1),1.5,95,(.86,.94,1),1.2); area((.6,-5.2,2.6),(0,-2,1),2.2,70,(1,.92,.8)); setup(.55); [box(-.1+i*.33,-1.72+.22*(i%2),0,.26,.20,.03+.03*(i%2),mat('cl'+c,tex='denim_fabric',sc_=2,mul=c,r=.95),i,bev=.012) for i,c in enumerate(('#23466f','#8a2f3a','#efe9dc'))]; bag(.10,-1.35,0,'#2d5a3f',.3)
    look((-.30,-4.75,1.46),(.04,-1.8,.98),26,3.2,(0,-2.1,1.3)); return [('hero','idle_look_around_01',6,(.02,-2.15,0),-78,0),('M17','sit_chair_gestic_shrug_01',10,(1.08,-1.35,0),200,.0),('M08','sit_chair_idle_look_around',30,(-1.06,-1.0,0),-30,0)]
def hostel_gist():
    fresh(); hostel(); sky((.03,.06,.15),.5); bulb((-.05,-1.72,.42),26,(1,.68,.36),.07); lathe(-.05,-1.72,0,[(0,0),(.09,0),(.09,.03),(.05,.05),(.055,.22),(.03,.27),(0,.28)],mat('lamp','#ffd08a',.3,e=9)); area((-1.75,-2.4,1.9),(1,-2.2,.8),1.3,14,(.45,.62,1),1.2); area((1.6,-5.0,2.5),(0,-2,.8),1.6,12,(1,.7,.45)); setup(1.0)
    look((-.12,-4.65,1.32),(.02,-1.4,.86),27,2.8,(0,-1.7,1.1)); return [('hero','sit_chair_idle_relaxed_01',12,(-1.02,-1.45,0),-24,0),('M17','sit_chair_gestic_shrug_01',2,(1.06,-1.05,0),205,0),('M04b','sit_chair_idle_look_around',40,(1.10,-1.95,0),168,0),('F05b','gestic_laugh_loud',20,(-.02,-.62,0),-88,0)]
SPOT={'moria':('IYA MORIA','Amala  Ewedu  Gbegiri','#8f1f1c','#ffd84a','amala'),'mavise':('MAVISE','Food that makes sense','#1f5a34','#ffffff','rice'),'korede':('KOREDE SPAG','Spag  Egg  Sausage','#d9541e','#fff4d8','spag'),'cits':('CITS BEANS','Ewa Agoyin and bread','#6a3b1d','#ffe6a8','amala'),'cafe':('2001 CAFETERIA','New Hall','#17457a','#ffffff','rice'),'mara':('MARA PEPPERSOUP','Hot and spicy','#a11717','#fff1cf','amala'),'item7':('ITEM 7 GO','Party Rice     Shawarma','#262c34','#ffffff','rice'),'other':('FOOD IS READY','Come and chop','#24623a','#ffe27a','rice')}
def eat(spot='moria'):
    I7=spot=='item7'
    fresh(); T,S,bg,fg,food=SPOT[spot]; F=mat('fl',tex='concrete_floor_worn_001',sc_=.4,r=.7); box(0,-3,-.05,12,10,.05,F,bev=0); W=mat('w',tex='painted_plaster_wall',sc_=.4,mul='#ecd9a0',r=.85); D=mat('d',tex='painted_plaster_wall',sc_=.4,mul='#8f1f1c',r=.5); W=mat('w7','#262c34',.42,.15) if I7 else W; box(0,.06,0,7,.12,1.05,D,bev=0); box(-2.5,.06,1.05,2,.12,1.75,W,bev=0); box(2.5,.06,1.05,2,.12,1.75,W,bev=0); box(0,.06,2.25,3.0,.12,.55,W,bev=0); box(0,-.16,1.02,3.1,.5,.05,mat('ct',tex='wood_table_001',sc_=.7,r=.5))
    box(0,1.5,0,5.4,.05,3,mat('in',tex='painted_plaster_wall',sc_=.4,mul='#cdb98a',r=.9),bev=0); bulb((0,.8,2.1),40,(1,.78,.5)); [asset('brass_pot_01',x,-.10,1.07,x,1.15) for x in(-1.1,-.6)]; asset('pot_enamel_01',1.0,-.12,1.07,.4,1.3); asset('plastic_crate_01',-2.4,-.45,0,.2); asset('plastic_crate_01',-2.4,-.45,.265,.25); asset('plastic_bottle_gallon',2.2,-.4,0) if os.path.exists(KA+'models/plastic_bottle_gallon/plastic_bottle_gallon.blend') else 0
    if I7:
        K=mat('char','#262c34',.42,.15); box(0,-.14,2.26,9.6,.16,1.1,K,bev=.01); box(0,-.225,2.26,9.6,.02,.04,mat('led7','#ff2a20',.4,e=6),bev=0); text(T,0,-.225,2.76,.42,mat('sf7','#ffffff',.4,e=.35)); text(S,0,-.225,2.47,.16,mat('sg7','#ffc400',.4,e=.25))
        for x,c in((-1.16,'#fff0cf'),(-.52,'#ffb26b')): box(x,1.45,1.42,.52,.03,.46,mat('mn'+c,c,.4,e=1.3),bev=0)
        for sx in(-1,1): box(sx*2.55,-.005,1.12,1.75,.02,1.1,mat('gls','#0d151b',.05),bev=0); [box(sx*(1.66+q*.6),-.02,1.08,.05,.04,1.18,K,bev=0) for q in range(4)]; [box(sx*(1.98+q*.62),-.018,1.42,.40,.012,.56,mat('ps%d%d'%(q,sx),c,.4,e=.8),bev=0) for q,c in enumerate(('#ffe0a8','#ff8a4a'))]
    else: box(0,-.10,2.42,3.7,.07,.72,mat('sg'+spot,bg,.45)); text(T,0,-.145,2.72,.40 if len(T)<12 else .29,mat('sf'+spot,fg,.5)); text(S,0,-.145,2.52,.13,mat('sf2'+spot,'#ffffff',.5))
    C=mat('zinc',tex='corrugated_iron_02',sc_=.6,r=.5); o=box(0,-2.0,3.42,7.4,4.0,.03,C,bev=0); o.rotation_euler=(-.05,0,0); [rod((sx*2.9,-3.7,0),(sx*2.9,-3.7,3.3),.04,mat('post','#7b8b8f',.5)) for sx in(-1,1)]
    tc=mat('oil'+spot,tex='denim_fabric',sc_=1.2,mul='#c93b2c',r=.3)
    for i,(x,y) in enumerate(((0,-2.25),(-2.1,-1.5),(2.15,-1.45))): box(x,y,.70,.95,.75,.03,tc,0,bev=.01); [rod((x+sx*.42,y+sy*.32,0),(x+sx*.42,y+sy*.32,.70),.018,mat('leg','#dcdcd6',.4)) for sx in(-1,1) for sy in(-1,1)]
    for x,y,a in((0,-1.62,PI),(-.98,-2.25,-PI/2),(.98,-2.2,PI/2),(-2.1,-.88,PI),(2.15,-.82,PI),(-1.3,-1.5,PI/2),(2.9,-1.5,PI/2)): asset('plastic_monobloc_chair_01',x,y,0,a)
    plate(.0,-2.13,.732,food); plate(.30,-2.33,.732,'rice'); plate(-2.05,-1.4,.732,'rice'); [lathe(x,y,.73,[(0,0),(.032,0),(.036,.15),(.014,.2),(.014,.225),(0,.225)],mat('bot%d'%i,c,.12)) for i,(x,y,c) in enumerate(((.24,-2.02,'#7a2a10'),(-.28,-2.05,'#bcd8df'),(2.3,-1.4,'#e07a1b')))]
    sky((.55,.78,1),1.2); sun(238,38,5.2); area((.9,-5.8,2.4),(0,-1.8,1.1),2.6,170,(1,.94,.84)); setup(.35); look((.34,-4.75,1.42),(.02,-1.35,1.44),24,3.8,(0,-1.75,1.2)); return [('hero','sit_table_idle_touch_face',24,(0,-1.64,0),-90,0),('F11','sit_table_idle_neutral_01',10,(.98,-2.16,0),180,0),('M08','sit_chair_idle_relaxed_01',30,(-2.1,-.92,0),-86,0),('F03b','idle_waiting_01',20,(1.15,-.72,0),95,0),('M05s','gestic_listen_relaxed_01',0,(.35,.62,.0),-95,0)]
def party():
    "an open-air night party on the field beside a hostel block"
    fresh(); sky((.007,.013,.045),1.0); K=mat('spk','#141416',.55); G=mat('grl','#26272b',.35,.6)
    gr=add([(-22,-14,0),(22,-14,0),(22,30,0),(-22,30,0)],[(0,1,2,3)],mat('pg',tex='concrete_floor_worn_001',sc_=.35,mul='#9a8f80',r=.85)); W=mat('blk',tex='painted_plaster_wall',sc_=.3,mul='#d8c48e',r=.85); B=mat('bnd','#8e2f22',.7); wl=mat('wlit','#ffd58a',.5,e=5); wd=mat('wdk','#141a22',.25); RF=mat('rf','#5a5148',.8)
    Y=9.; box(0,Y+2,0,30,4,9.4,W,bev=0); [box(0,Y-.35,z,30,.9,.16,W,bev=0) or box(0,Y-.78,z+.16,30,.06,.85,B if k else W,bev=0) for k,z in enumerate((3.05,6.15))]; box(0,Y+1.6,9.4,31,6,.25,RF,bev=0)
    for f in range(3):
        for q in range(12): x=-13.2+q*2.4; lit=(q*7+f*5)%5 in(0,2); box(x,Y-.03,f*3.1+1.0,1.15,.05,1.25,wl if lit else wd,bev=0); [box(x+u*.3,Y-.07,f*3.1+1.0,.03,.03,1.25,mat('fr','#6d5a42',.6),bev=0) for u in(-1,0,1)]
    [rod((-14.4+q*4.8,Y-.72,0),(-14.4+q*4.8,Y-.72,9.4),.13,W) for q in range(7)]
    # canopy, sound and the DJ
    P=[(-2.3,1.0),(2.3,1.0),(2.3,3.6),(-2.3,3.6)]; [rod((x,y,0),(x,y,2.5),.035,mat('tp','#d5d8dc',.35,.6)) for x,y in P]; tw,tb=mat('tw','#f1efe6',.8),mat('tb','#1f5fae',.8); V=[(*p,2.5) for p in P]+[(0,2.3,3.5)]; [add([V[a],V[(a+1)%4],V[4]],[(0,1,2)],tw if a%2 else tb) for a in range(4)]; [box((P[a][0]+P[(a+1)%4][0])/2,(P[a][1]+P[(a+1)%4][1])/2,2.24,4.6 if a%2==0 else .02,.02 if a%2==0 else 2.6,.27,tb if a%2 else tw,bev=0) for a in range(4)]
    for sx in(-1,1):
        for z in(0,1.02):
            box(sx*2.95,.7,z,.86,.62,1.0,K,bev=.02)
            for zz,q in((.36,1.),(.80,.42)): o=lathe(0,0,0,[(.0,.05),(.10*q,.03),(.27*q,.0),(.31*q,.02),(.31*q,-.01)],G,32); o.location=(sx*2.95,.385,z+zz); o.rotation_euler=(PI/2,0,0)
    box(0,1.5,0,2.2,.7,.98,mat('dj','#c8392b',.7),bev=.02); box(-.4,1.5,.98,.42,.34,.07,K); box(.4,1.5,.98,.42,.34,.07,K); box(0,1.42,.98,.36,.25,.02,mat('lp','#8d9096',.4,.5)); box(0,1.55,.99,.36,.015,.25,mat('lp2','#9fd4ff',.3,e=2.5),tilt=-.25)
    C=('#ffb14a','#ffd98a','#ff5a3c','#ffd24a','#4fc3ff'); T=[(-4.6,.6),(-4.4,-3.6),(4.4,-3.6),(4.6,.6)]; [rod((x,y,0),(x,y,3.7),.04,mat('pl','#6a5a48',.8)) for x,y in T]
    for r,(a,b) in enumerate((((-4.6,.6,3.6),(4.4,-3.6,3.6)),((-4.4,-3.6,3.6),(4.6,.6,3.6)),((-4.6,.6,3.6),(4.6,.6,3.6)),((-4.4,-3.6,3.5),(4.4,-3.6,3.5)))):
        n_=26; L=[tuple(a[k]+(b[k]-a[k])*i/n_-(.62*4*(i/n_)*(1-i/n_) if k==2 else 0) for k in range(3)) for i in range(n_+1)]; [rod(p,q,.005,K,5) for p,q in zip(L,L[1:])]
        for i,p in enumerate(L[1:-1]): c=C[(i+r)%5]; o=lathe(0,0,0,[(0,-.09),(.03,-.072),(.04,-.042),(.024,-.012),(0,0)],mat('fb'+c,c,.3,e=9),10); o.location=p
    [asset('plastic_monobloc_chair_01',x,y,0,a) for x,y,a in((-3.5,-1.2,1.9),(-3.7,-2.0,1.6),(3.5,-1.3,-1.8),(3.75,-2.2,-1.5))]; asset('plastic_crate_01',3.1,-.25,0,.3)
    for x,y,z,c,e in((-3.3,.2,3.3,(1,.20,.40),190),(3.3,.2,3.3,(.16,.45,1),210),(0,.6,3.4,(1,.62,.22),130)): area((x,y,z),(x*.1,-2.2,.6),.4,e,c)
    area((1.8,-5.6,2.8),(0,-2.2,1.1),1.6,130,(1,.80,.58)); area((-3.4,-4.6,2.6),(0,-2,1),1.2,45,(.65,.5,1)); bulb((-6,7.4,3),260,(1,.72,.40),.2); bulb((6,7.4,3),260,(1,.72,.40),.2); setup(.75)
    look((.14,-5.75,1.22),(0,-1.6,1.60),24,2.8,(0,-2.75,1.2)); return [('hero','dancing_cool',30,(0,-2.75,0),-88,0),('F05','dancing_affective',20,(1.05,-1.75,0),-112,0),('M17','dancing_neutral',50,(-1.05,-1.70,0),-68,0),('F03b','dancing_neutral',10,(.55,-.7,0),-95,0),('M04b','dancing_cool',12,(-2.1,-.9,0),-60,0),('F11','cheer_03',10,(2.1,-.8,0),-120,0),('M05s','idle_neutral_01',5,(0,2.0,0),-90,0)]
IN=dict(party=party,class_empty=class_empty,class_sleep=class_sleep,read_night=read_night,hostel_search=hostel_search,hostel_gist=hostel_gist,**{'eat_'+k:(lambda k:lambda:eat(k))(k) for k in SPOT})
WHO={'M12':'Male_Adult_12','M18':'Male_Adult_18','M04':'Male_Adult_04','F08':'Female_Adult_08','F03':'Female_Adult_03','F17':'Female_Adult_17','M17':'Male_Adult_17','M08':'Male_Adult_08','F05':'Female_Adult_05','F11':'Female_Adult_11','M04b':'Male_Adult_04','F03b':'Female_Adult_03','F05b':'Female_Adult_05','M05s':'Male_Adult_17','FP2':'Female_Party_02','F06':'Female_Adult_06','F10':'Female_Adult_10','B04':'Business_Male_04','M15':'Male_Adult_15','MF2':'Medical_Female_02','MM1':'Medical_Male_01'}
def people_for(act,hero):
    P=[]
    for w,m,f0,at,face,l in act:
        k=WHO[hero if w=='hero' else ('F05' if hero in('M12','M18','M04','M15','B04','MM1') else 'M17') if w=='P' else w]
        if w!='hero' and k==WHO[hero]: k=WHO['M17' if k!='Male_Adult_17' and k[0]=='M' else 'FP2']
        P.append((Person(k),m,f0,at,face,l))
    return P
def pose_all(P,i,S=1.): # i = output frame at 15 fps
    for p,m,f0,at,face,l in P: p.sc=S; p.pose(m,f0+i*2,at,face,travel=1. if 'walk' in m or 'run' in m else None,lift=l)
if __name__=='__main__':
    n=sys.argv[1]; hero=sys.argv[2]; act=IN[n](); P=people_for(act,hero); pose_all(P,int(sys.argv[3]) if len(sys.argv)>3 else 10); sc.cycles.samples=20; sc.render.resolution_percentage=int(sys.argv[4]) if len(sys.argv)>4 else 45; sc.render.image_settings.file_format='JPEG'; sc.render.filepath=f'/home/claude/pp/o_{n}.jpg'; bpy.ops.render.render(write_still=True)
