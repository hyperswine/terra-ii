"""Build NER miniatures in millitiles, forward -Z. Crew pivot at the waist."""
from math import cos, sin, pi
from pathlib import Path
from runpy import run_path

geo = run_path(str(Path(__file__).with_name("bake-hive-models.py")))
Sculpt, place = geo["Sculpt"], geo["place"]
OUTPUT = Path(__file__).resolve().parents[1] / "models/units/ner.fpr"


def loft(m, ink, *levels, sides=10):
    """Horizontal elliptical sections, including top and bottom faces."""
    x,y,z,_,_ = levels[0]
    rings = [[(x,y,z)]*sides]
    for x,y,z,w,d in levels:
        rings.append([(x+w*cos(2*pi*i/sides), y, z-d*sin(2*pi*i/sides))
                      for i in range(sides)])
    m.rings(ink, rings+[[(x,y,z)]*sides])


def block(m, ink, x,y,z, w,h,d):
    # Raised corners leave a bevel highlight even at the battlefield camera scale.
    outline = [(-.7,-1),(-1,-.7),(-1,.7),(-.7,1),(.7,1),(1,.7),(1,-.7),(.7,-1)]
    rings = [[(x+w*i*a,y+h*b,z+d*j*a) for i,j in outline]
             for a,b in [(0,-1),(1,-1),(1,.69),(.84,1),(0,1)]]
    m.rings(ink,rings)


def specialist_head(m, role):
    # Shared face, distinct hair silhouettes and field equipment.
    m.pod('hair',0,739,-66,183,142,193)
    m.pod('skin',0,634,-265,30,44,35)
    for s in (-1,1):
        m.pod('skin',s*150,632,-82,27,48,27)
        m.limb('boots',(s*22,721,-268,12),(s*116,741,-220,15))
        m.pod('boots',s*66,678,-262,30,14,15)
        m.pod('amber',s*66,682,-275,11,9,7)
    m.limb('boots',(-46,581,-248,8),(0,579,-261,9),(46,581,-248,8))
    if role=='lancer':
        # Gathered braids spill out of a raised, open cowl.
        loft(m,'violet',(0,420,78,271,188),(0,679,100,235,142),(0,831,64,175,122))
        for s in (-1,1):
            m.limb('violet',(s*198,487,-164,72),(s*215,710,-142,65),(s*134,834,40,57))
            m.pod('cyan',s*168,617,-131,21,32,23)
        for i in range(-3,4):
            x=i*46
            m.limb('hair',(x,790-abs(i)*8,-214,27),(x-38,874-abs(i)*12,-99,44),
                   (x*.65,879,82,36),(x*.74,817+(i%2)*34,219,30))
        m.pod('hair',-30,843,186,132,103,134)
        m.limb('team',(-114,848,262,14),(45,849,295,18))
    elif role=='sapper':
        # Swept copper spikes, high cloth mask and scarf tails.
        for i in range(-3,4):
            x=i*46
            m.limb('hair',(x+50,776,-138,69),(x,868-abs(i)*14,-132,64),
                   (x-124,848+i*20,-221,3))
            m.limb('hair',(x,758,40,64),(x-70,846,63,55),(x-139,775+i*30,174,3))
        loft(m,'violet',(0,441,-99,219,194),(0,577,-114,205,217),(0,645,-117,169,185))
        for i in range(2):
            m.limb('ink',(-161,569-i*51,-217,14),(12,583-i*55,-325,17),(166,595-i*54,-219,11))
            m.limb('violet',(-131,511,101,65),(-305,446,277,60),
                   (-510,350-i*99,421,48),(-698+i*107,394-i*132,512,4))
    else:
        for i in range(6):
            m.limb('hair',(133,756,-158+i*46,47),(38,865,-178+i*41,60),
                   (-137,806,-141+i*38,54),(-197,715,-135+i*37,6))
        block(m,'boots',0,683,-254,173,61,58)
        block(m,'violet',0,688,-288,156,43,36)
        block(m,'cyan',0,696,-326,115,11,6)
        for s in (-1,1):
            m.pod('boots',s*180,669,-57,81,119,122)
            m.pod('pads',s*233,669,-57,48,82,87)
            m.pod('violet',s*274,669,-57,23,56,58)


def specialist_kit(m, role):
    if role=='lancer':
        # Broad induction gauntlet. The open palm is the origin of the pulse.
        m.limb('ink',(375,392,-322,119),(423,492,-704,101),ribs=10)
        for i in range(4):
            m.limb('cyan',(386+i*9,411+i*19,-399-i*70,128-i*4),
                   (388+i*9,418+i*19,-426-i*70,128-i*4),ribs=10)
        m.pod('boots',426,515,-793,123,126,64)
        m.pod('cyan',426,518,-852,53,52,19)
        for i in range(4):
            x=338+i*58
            m.limb('boots',(x,555,-793,34),(x+i*21-31,666,-812,28),
                   (x+i*34-52,720-abs(1-i)*24,-842,21))
        m.limb('boots',(350,502,-787,44),(256,552,-832,27))
        for i in (-1,1):
            m.limb('pads',(i*176,230,245,65),(i*206,517,216,69))
            m.limb('cyan',(i*194,452,238,74),(i*200,491,232,72))
    elif role=='sapper':
        # Open instrument case at the feet, braced lid with two bright latches.
        block(m,'case',0,120,-623,413,115,205)
        block(m,'lining',0,235,-619,369,13,168)
        for s in (-1,1):
            block(m,'clamp',s*299,167,-823,51,49,22)
            block(m,'clamp',s*379,139,-627,24,109,186)
            block(m,'lining',s*179,273,-584,98,40,84)
        block(m,'case',0,360,-419,392,146,32)
        block(m,'lining',0,372,-450,352,117,11)
        block(m,'cyan',178,313,-596,99,14,90)
        m.limb('cyan',(164,335,-566,74),(164,375,-566,74),ribs=6)
        block(m,'amber',-228,284,246,32,37,29)
    else:
        # Five splayed vanes and a handheld signal display.
        block(m,'ink',0,420,296,246,142,94)
        for i in range(-2,3):
            h=1070-abs(i)*72
            x=i*248
            m.limb('boots',(i*73,415,321,46),(x,h,425,33))
            m.limb('violet',(x*.77,h-121,402,39),(x,h,425,36))
            m.pod('signal',x,h,425,35,43,35)
        block(m,'pads',0,394,395,168,94,21)
        for i in range(3):
            block(m,'signal',0,345+i*46,418,43+42*i,11,8)
        block(m,'boots',0,267,-479,248,28,145)
        block(m,'cyan',0,299,-482,210,10,119)
        for i in range(5):
            block(m,'signal',i*65-130,314,-457,17,16,25+i*13)


def mask(m, shade):
    # A narrow amber slit under the hood, or the marksmen's studded black visor.
    if shade:
        loft(m,'violet',(0,437,0,270,216),(0,693,-44,255,240),
             (0,843,-91,203,239),(0,917,-60,104,102))
        for s in (-1,1):
            m.limb('ink',(s*191,461,-161,88),(s*169,726,-219,84),(0,844,-317,65))
            m.limb('violet',(s*230,498,-171,30),(s*202,750,-253,32),(0,870,-331,26))
        loft(m,'boots',(0,474,-262,47,77),(0,667,-224,181,136),(0,812,-192,122,118))
        m.limb('amber',(-136,686,-298,9),(0,667,-361,18),(136,686,-298,9))
        for i in range(4):
            block(m,'cyan',i*42-63,309,-240,10,22,7)
    else:
        loft(m,'pads',(0,527,-81,170,169),(0,695,-92,213,218),
             (0,817,-87,176,179),(0,862,-66,81,101))
        m.pod('boots',0,680,-232,182,160,131)
        for s in (-1,1):
            m.pod('ink',s*182,660,-86,45,87,94)
            m.pod('cyan',s*221,669,-86,12,18,23)
            for i in range(3):
                m.pod('cyan',s*(48+i*20),622+i*51,-358+i*7,13,15,17)
    # Ragged layers drape across the back, longer on the outside shoulder.
    loft(m,'ink',(-42,-79,401,444,69),(0,178,335,452,114),(0,407,163,363,146))
    for i in range(-3,4):
        x=i*119
        bottom=64-abs(i)*63-(i%2)*91
        m.limb('ink',(x*.54,499,31,101),(x*.93,308,301,111),
               (x*1.18,bottom,458,49))
        m.limb('violet',(x*.75,441,232,51),(x,277,397,39),(x*1.18,bottom+35,504,12))
    for s in (-1,1):
        m.limb('violet',(s*318,442,90,55),(s*245,508,-146,59),(0,420,-295,51))


def squad(shade):
    m=Sculpt()
    if shade:
        poses=[('shade',-260,-225,.88,.17),('shadow',363,269,.70,-.32)]
    else:
        poses=[('low',-348,-148,.79,.06),('high',309,262,.86,-.06)]
    for role,x,z,k,yaw in poses:
        place(m,scout(role),x,z,k,yaw)
    return m


def dummy():
    m=Sculpt()
    m.limb('boots',(0,130,0,43),(0,878,0,65))
    for i in range(3):
        a=i*2*pi/3
        x,z=553*sin(a),553*cos(a)
        m.limb('pads',(0,626,0,57),(x,58,z,40))
        m.limb('ink',(0,205,0,31),(x*.66,232,z*.66,24))
        block(m,'boots',x,41,z,88,40,86)
        m.limb('amber',(x*.84,144,z*.84,44),(x*.90,112,z*.90,42))
    loft(m,'pads',(0,614,0,127,131),(0,870,0,161,150))
    loft(m,'ink',(0,1120,0,231,230),(0,1324,0,275,264),(0,1462,0,193,207),(0,1502,0,96,116))
    m.pod('boots',0,1248,-179,230,151,131)
    for s in (-1,1):
        m.limb('amber',(s*219,1341,-188,14),(s*120,1312,-284,34),(0,1281,-315,42),(0,1196,-307,7))
        m.pod('team',s*233,1258,-16,41,55,76)
        for j in range(2):
            m.limb('holo',(s*181,1120-j*73,0,91),(s*362,1056-j*73,0,94),(s*497,931-j*73,0,19))
        for j in range(6):
            block(m,'bits',s*(451+j*31),887+(j*97)%292,(-1)**j*94,19,20,18)
    loft(m,'ink',(-82,606,0,475,326),(0,902,0,334,249))
    for i in range(14):
        a=i*pi/7
        x,z=sin(a),cos(a)
        m.limb('ink' if i%3==1 else 'violet',(x*176,1110,z*149,103),
               (x*303,893,z*214,104),(x*534-119,561-i*59%243,z*350,9))
    loft(m,'violet',(0,877,0,343,265),(0,1058,0,327,275),(0,1135,0,237,231))
    block(m,'boots',-138,957,-264,83,93,39)
    block(m,'holo',-138,941,-306,54,17,6)
    return m


def battery():
    m=Sculpt()
    loft(m,'ink',(0,45,0,872,772),(0,342,0,785,722),(0,527,0,584,515),sides=8)
    for s in (-1,1):
        for j in (-1,1):
            m.limb('pads',(s*477,377,j*379,142),(s*749,86,j*630,123))
            block(m,'boots',s*746,64,j*635,193,61,173)
            block(m,'amber',s*745,139,j*711,81,20,34)
            block(m,'violet',s*358,301,j*637,62,153,48)
        block(m,'pads',s*738,264,0,76,151,287)
        block(m,'pads',0,278,s*709,237,171,59)
        for j in (-1,1):
            m.limb('violet',(j*140,181,s*774,21),(0,396,s*774,29))
            m.limb('team',(j*104,392,s*774,13),(0,187,s*774,18))
        for i in range(4):
            block(m,'team',s*817,258,i*103-158,8,67,20)
    loft(m,'boots',(0,502,0,507,476),(0,671,0,435,406))
    loft(m,'charge',(0,552,0,491,453),(0,590,0,482,447))
    loft(m,'turret',(0,635,0,403,382),(0,822,45,478,433),(0,1012,81,306,318))
    for s in (-1,1):
        m.limb('rail',(s*317,866,311,185),(s*370,1015,-132,146),(s*362,1458,-877,23))
        m.limb('trim',(s*458,880,279,61),(s*479,1067,-151,57),(s*375,1469,-885,14))
        m.limb('arc',(s*228,1008,-208,33),(s*266,1127,-418,34),(s*329,1414,-833,11))
        block(m,'indicator',s*497,924,0,21,16,85)
        for i in range(4):
            block(m,'rail',s*174,828+i*43,455-i*27,100,15,35)
    m.limb('rail',(0,842,-157,211),(0,1048,-430,178),ribs=12)
    m.limb('arc',(0,1049,-430,151),(0,1082,-485,133),ribs=12)
    return m


def scout(role):
    m=Sculpt()
    sniper, jack, caller = role=='ghost', role=='jack', role=='guide'
    specialist=role in ('lancer','sapper','jammer')
    shade=role in ('shade','shadow')
    marksman=role in ('low','high')
    kneel=sniper or role in ('eyes','sapper','low','shade')
    hip=415 if kneel else 665
    cloth='snow' if sniper else 'ink' if jack or shade or marksman else 'violet'
    for s in (-1,1):
        back=kneel and s==1
        foot=460 if back else -322 if kneel else s*134
        knee=65 if back else -350 if kneel else foot-38
        x=206*s
        m.limb('boots',(x,100,foot,89),(x,119 if back else 331,knee,97),
               (s*145,hip,0,129),ribs=8)
        block(m,'boots',x,48,foot-59,106,46,167)
        loft(m,'boots',(x,81,foot-55,113,152),(x,130,foot-40,105,124),
             (x,173,foot,87,83))
        block(m,'pads',x,105,foot-159,93,30,69)
        if not back:
            m.limb('pads',(x,178,foot,94),(x,208,foot,98))
            m.limb('boots',(x,347,knee,109),(s*161,hip-46,0,124))
        block(m,'pads',x,110 if back else 328,knee-63,97,92,67)
        block(m,'pads',s*231,hip-38,0,71,93,96)
    m.parts['legs']=m.parts.pop('boots')
    m.parts['shins']=m.parts.pop('pads')
    # Upper body local origin is the belt. Legs stay planted during a scan.
    loft(m,'ink',(0,-80,0,222,147),(0,100,12,188,126),(0,390,-48,289,190),
         (0,498,-61,222,126))
    block(m,'pads',0,290,-190,187,136,47)
    block(m,'boots',0,316,152,209,181,102)
    block(m,'pads',0,352,234,171,99,42)
    block(m,'ink',0,344,277,136,75,12)
    for i in range(-1,2):
        block(m,'ink',i*115,144,-180,52,72,53)
        block(m,'pads',i*115,185,-223,52,23,21)
    for s in (-1,1):
        m.limb('pads',(s*156,213,-226,23),(s*186,448,-158,41),(s*140,472,134,32))
        block(m,'team',s*240,43,0,47,39,93)
    # The split compass is deliberately broad enough to show from behind.
    for side in (-1,1):
        m.limb('violet',(side*119,284,288,19),(0,391,288,26))
        m.limb('team',(side*86,403,286,13),(0,300,288,17))
    m.limb('team',(0,273,293,4),(0,353,294,33),(0,437,293,3))
    if jack or sniper:
        # Split storm coat / wind-blown, uneven snow mantle.
        for s in (-1,1):
            loft(m,cloth,(s*223,-hip+92,382,238,148),(s*153,24,216,171,140),
                 (s*132,405,92,181,176),(s*97,489,17,128,94))
            m.limb('violet',(s*337,-hip+135,446,29),(s*249,36,312,24),(s*212,332,208,17))
    if sniper:
        for i in range(9):
            x=(i-4)*89
            m.limb('silver' if i%3==0 else 'snow',(x*.6,428,135,77),
                   (x*.91,137,325,87),(x*1.23,-175-(i*71)%200,605,6))
    if caller:
        m.limb('ink',(-143,427,229,31),(-226,849,278,18))
        m.pod('amber',-226,850,278,28,34,28)
    # Faces sit in shadow within the hood. Jack has swept silver hair and spectacles.
    loft(m,cloth,(0,388,-42,237,212),(0,521,-66,261,228),(0,559,-71,198,174))
    if not (shade or marksman):
        m.pod('skin',0,649,-116,162,184,164)
    if jack or caller:
        m.pod('skin',0,631,-267,32,42,35)
        m.limb('boots',(-54,581,-248,8),(0,580,-263,10),(54,583,-249,7))
        for s in (-1,1):
            m.pod('skin',s*151,637,-90,23,44,29)
            m.limb('boots',(s*29,725,-267,12),(s*121,745,-217,15))
            if caller:
                m.pod('boots',s*72,686,-265,40,24,19)
                m.pod('amber',s*72,692,-281,22,10,9)
    if shade or marksman:
        mask(m,shade)
    elif specialist:
        specialist_head(m,role)
    elif jack:
        m.limb('boots',(-117,691,-270,13),(116,691,-270,13))
        m.pod('silver',0,725,-67,186,151,173)
        for i in range(-2,3):
            m.limb('snow' if i in (-2,1) else 'silver',(i*65,776,-235,38),
                   (i*66-32,847,-118,57),(i*59-53,764,120,12))
        for s in (-1,1):
            m.pod('amber',s*73,679,-265,69,44,18)
            m.limb('ink',(s*132,675,-254,15),(s*161,668,-59,14))
            m.limb('violet',(s*44,198,-243,25),(s*209,484,-181,65),(s*208,567,-48,38))
        m.pod('pads',0,536,-211,112,38,43)
        for s in (-1,1):
            m.limb('pads',(s*133,631,-170,18),(s*81,553,-233,31),(0,534,-230,27))
            m.limb('violet',(s*199,379,254,16),(s*196,94,331,26),(s*288,-523,500,32))
            block(m,'amber',s*133,396,-223,16,16,12)
        m.limb('skin',(116,364,-590,26),(42,315,-620,16))
    elif caller:
        m.pod('ink',0,758,-89,185,128,193)
        block(m,'violet',0,770,-246,202,27,151)
        for s in (-1,1):
            m.pod('pads',s*161,647,-76,52,96,90)
            m.pod('team',s*201,658,-72,25,42,51)
    else:
        loft(m,cloth,(0,432,21,225,205),(0,649,-10,236,230),
             (0,838,-86,201,239),(0,910,-92,108,107))
        for s in (-1,1):
            m.limb(cloth,(s*171,485,-180,78),(s*172,738,-212,75),(0,848,-308,67))
        m.pod('ink',0,621,-246,161,121,70)
        if sniper:
            m.pod('cyan',86,704,-295,64,53,37)
            m.limb('violet',(-169,568,-165,42),(-214,743,-180,26),(-94,871,-160,26))
    # Different silhouettes and hand positions for each assignment.
    for s in (-1,1):
        if shade:
            elbow,hand=((-438,157,-112),(-482,20,-484)) if s==-1 else ((399,212,175),(466,74,318))
        elif marksman:
            elbow,hand=((-373,258,-186),(-41,419,-740)) if s==-1 else ((361,368,-78),(137,401,-383))
        elif role=='lancer':
            elbow,hand=((375,392,-322),(426,515,-775)) if s==1 else ((-449,180,51),(-548,49,-146))
        elif role=='sapper':
            elbow,hand=((388,234,-228),(201,355,-525)) if s==1 else ((-384,138,-106),(-272,91,-393))
        elif role=='jammer':
            elbow,hand=(s*366,173,-97),(s*214,265,-477)
        elif caller:
            elbow,hand=((383,460,-361),(484,529,-678)) if s==1 else ((-340,203,-146),(-206,355,-303))
        elif jack:
            elbow,hand=((373,213,-149),(129,398,-542)) if s==1 else ((-352,170,-109),(-224,160,-472))
        elif sniper:
            elbow,hand=((-368,265,-190),(-151,411,-758)) if s==-1 else ((353,365,-35),(166,385,-398))
        else:
            elbow,hand=(s*328,411,-314),(s*172,648,-434)
        m.limb('ink' if jack else 'pads',(s*242,421,-19,119),(*elbow,94),(*hand,65),ribs=8)
        m.pod(cloth,s*271,431,-67,137,140,162)
        m.pod('team',s*382,444,-71,39,67,85)
        m.pod('ink',s*409,444,-71,26,42,51)
        m.limb('violet',(s*242,424,-140,15),(s*288,481,-128,22),(s*363,462,-118,14))
        # Gauntlet cuffs between the elbow and glove.
        m.limb('violet',*(tuple(a+(b-a)*f for a,b in zip(elbow,hand))+(83,) for f in (.60,.77)))
        m.pod('boots',*hand,77,79,94)
    if shade:
        for i in range(3):
            m.limb('amber',(-514+i*35,29,-540,9),(-534+i*35,-26,-609,5))
    elif marksman:
        block(m,'ink',53,485,-577,86,78,418)
        block(m,'pads',53,526,-660,91,34,327)
        m.limb('boots',(53,504,-970,48),(53,504,-1544,28))
        m.limb('pads',(53,504,-1460,38),(53,504,-1579,38))
        block(m,'violet',53,574,-557,32,37,46)
        m.limb('boots',(53,624,-393,61),(53,624,-758,68))
        m.pod('cyan',53,624,-761,46,46,13)
    elif specialist:
        specialist_kit(m,role)
    elif caller:
        m.limb('team',(-193,440,225,39),(-193,520,225,34))
        m.limb('boots',(484,539,-684,36),(514,570,-849,22))
    elif jack:
        block(m,'pads',0,186,-488,272,25,159)
        block(m,'cyan',0,217,-490,246,10,143)
        for i in range(7):
            block(m,'map',(i-3)*61,243,-501+(i%3-1)*62,33,26+(i*43)%91,38)
        m.limb('amber',(-81,249,-524,12),(-81,471,-524,12))
        m.pod('amber',-81,478,-524,32,32,32)
    elif sniper:
        block(m,'ink',66,481,-592,87,88,440)
        block(m,'pads',66,479,-1160,45,46,238)
        block(m,'ink',66,479,-1397,68,68,102)
        block(m,'violet',66,481,-810,101,69,129)
        for j in range(3):
            block(m,'silver',66,481,-775-j*47,104,73,9)
        block(m,'cyan',66,544,-1384,45,14,27)
        m.limb('pads',(66,615,-368,65),(66,615,-698,82),ribs=10)
        m.pod('cyan',66,615,-704,69,68,17)
    else:
        for s in (-1,1):
            m.limb('ink',(s*91,694,-319,71),(s*106,694,-573,104),ribs=10)
            m.pod('cyan',s*106,694,-579,78,78,24)
    for ink,faces in m.parts.items():
        if ink not in FIXED:
            m.parts[ink]=[[(x,y+hip,z) for x,y,z in face] for face in faces]
    return m


def drone():
    m=Sculpt()
    m.limb('ink',(0,35,-565,103),(0,60,-277,188),(0,77,143,111),(0,84,455,57),ribs=10)
    block(m,'violet',0,177,-127,138,44,214)
    block(m,'team',0,220,-102,98,15,87)
    m.pod('pads',0,12,-530,165,153,134)
    m.pod('cyan',0,-5,-626,109,109,63)
    m.pod('map',-26,23,-683,45,46,17)
    for s in (-1,1):
        # Cambered tapered wing, wingtip lights, paired tail booms and twin fins.
        profiles=[]
        for x,y,z,w,h in [(0,103,-91,227,70),(425,106,-68,194,52),
                          (906,155,-26,117,34),(1070,229,25,83,23)]:
            profiles.append([(s*x,y+j*h,z+i*w) for i,j in [(-1,0),(-.5,1),(.86,.28),(1,0),(-.52,-.65)]][::s])
        m.rings('pads',profiles)
        m.limb('violet',(s*180,156,-201,26),(s*439,156,-163,26),(s*878,188,-89,18))
        m.limb('team',(s*372,121,211,25),(s*397,121,408,24))
        m.limb('violet',(s*376,92,-184,89),(s*393,79,425,56),(s*415,114,758,39))
        loft(m,'ink',(s*415,99,602,62,186),(s*438,295,633,37,132),(s*470,440,694,24,85))
        block(m,'violet',s*465,412,680,37,39,94)
        block(m,'team',s*797,161,-36,73,25,119)
        block(m,'amber',s*1053,231,22,32,24,86)
        m.limb('ink',(s*101,10,-245,27),(s*169,-201,-271,22))
        m.pod('boots',s*169,-197,-264,36,54,58)
    block(m,'pads',0,134,674,429,34,95)
    m.limb('ink',(-155,163,685,32),(155,163,685,32))
    for s in (-1,1):
        block(m,'amber',s*334,165,668,43,14,63)
        m.limb('pads',(s*144,44,-232,42),(s*198,-46,-451,58),(s*117,-3,-572,33))
        m.limb('cyan',(s*97,162,-356,16),(s*42,199,-248,16))
    m.limb('ink',(0,97,300,64),(0,99,492,88))
    m.pod('cyan',0,107,488,67,66,24)
    return m


def relay():
    m=Sculpt()
    loft(m,'stone',(0,0,0,822,716),(0,136,0,751,658),(0,562,0,626,565),sides=16)
    loft(m,'ink',(0,346,0,723,651),(0,554,0,698,622),sides=16)
    loft(m,'pads',(0,528,0,811,715),(0,618,0,807,712),(0,899,0,343,321),sides=16)
    for i in range(16):
        a=i*pi/8
        x,z=cos(a),sin(a)
        m.limb('stone',(x*728,87,z*644,57),(x*672,548,z*601,44))
        m.limb('violet' if i%4==0 else 'ink',(x*786,612,z*686,18),(x*333,894,z*310,24))
        a+=pi/16
        m.limb('amber',(cos(a-.126)*700,446,sin(a-.126)*629,44),
               (cos(a+.126)*700,446,sin(a+.126)*629,44))
    for s in (-1,1):
        # Faceted paired solar arrays tilted outwards.
        m.limb('ink',(s*571,550,0,51),(s*958,833,0,42))
        for j in range(4):
            block(m,'ink',s*(780+95*j),763+j*49,0,58,28,354)
            for n in (-1,1):
                block(m,'glass',s*(780+95*j),794+j*49,n*163,44,10,154)
        block(m,'team',s*1063,925,0,22,19,351)
        block(m,'ink',0,197,s*681,183,188,66)
        block(m,'glass',0,160,s*741,136,144,18)
        block(m,'amber',0,325,s*756,124,23,17)
        for j in range(3):
            block(m,'pads',0,29+j*29,s*(902-j*64),197-j*8,27,54)
        block(m,'team',0,611,s*713,180,25,19)
    loft(m,'ink',(0,817,0,353,319),(0,921,0,312,281))
    loft(m,'cyan',(0,905,0,266,243),(0,1054,0,189,176))
    loft(m,'violet',(0,1048,0,236,227),(0,1107,0,212,192))
    # Roof dish revolves around the vertical axis through the beacon.
    m.limb('dish',(0,1090,0,59),(0,1240,0,38))
    for i in range(13):
        a=2*pi*i/12
        rim=(cos(a)*294,1320+sin(a)*214,-89+sin(a)*194)
        if i:
            center=(0,1248,50)
            m.parts['dish'] += [[center,last,rim],[center,rim,last]]
            m.limb('rim',(*last,17),(*rim,17))
        last=rim
    m.limb('rim',(0,1248,50,18),(0,1460,-234,16))
    m.pod('lamp',0,1460,-234,43,46,46)
    for i in range(5):
        block(m,'moss',-464+91*i,73,612+39*i,103,61+(i%3)*32,106)
        block(m,'moss',475-61*i,63,-601-42*i,85,103-(i%2)*28,94)
    return m


def courier():
    m=Sculpt()
    # Tapered nose and stepped spine, with a tinted bubble over the pilot.
    m.limb('pads',(0,31,-1002,82),(0,72,-582,214),(0,88,-62,298),
           (0,108,477,218),(0,96,694,142),ribs=10)
    m.limb('ink',(0,8,-1006,68),(0,-28,-453,182),(0,-72,244,166),(0,30,623,116))
    m.pod('boots',0,212,-432,202,177,403)
    m.pod('glass',0,227,-433,189,185,373)
    m.limb('amber',(0,309,-748,16),(0,410,-432,18),(0,353,-181,13))
    block(m,'ink',0,313,184,124,47,222)
    for i in range(4):
        block(m,'pads',0,363,39+i*78,105,13,21)
    for s in (-1,1):
        m.limb('amber',(s*99,45,-913,19),(s*149,74,-741,23))
        m.limb('boots',(s*253,-39,-357,98),(s*295,1,307,113),(s*245,17,659,89),ribs=8)
        block(m,'team',s*271,13,-368,68,27,18)
        m.limb('violet',(s*155,232,393,48),(s*192,451,652,12))
        # The annular cowling is open all the way through the wing.
        def at(a,r,y):
            return (s*(572+r*cos(a)),y,47+r*sin(a))
        def loop(r,y):
            return [at(i*pi/12,r,y) for i in range(24)][::s]
        m.rings('ink',[loop(239,171),loop(243,31),loop(295,45)])
        m.rings('pads',[loop(295,45),loop(339,118),loop(286,168),loop(239,171)])
        m.rings('cyan',[loop(240,133),loop(240,150)])
        for j in (-1,1):
            m.limb('pads',(s*176,104,j*216+73,116),(s*518,110,j*258+86,71),
                   (s*916,114,j*89+205,54),(s*1122,143,302,24))
        m.limb('violet',(s*836,106,64,55),(s*1118,139,306,45),(s*1174,383,426,12))
        m.pod('team',s*1122,149,294,29,32,34)
        m.pod('ink',s*572,141,47,78,63,78)
        m.pod('cyan',s*572,199,47,32,12,32)
        # Bake three phases so both rotors stay aligned through pitch and roll.
        for phase in range(3):
            for i in range(7):
                a=(i+phase/3)*2*pi/7
                m.limb('fan'+str(phase),(*at(a,46,119),25),(*at(a+.17,153,118),40),
                       (*at(a+.31,227,132),14),ribs=4)
    return m


def intercept():
    m=Sculpt()
    loft(m,'ink',(0,0,0,715,616),(0,192,0,594,527),(0,365,0,383,359),sides=12)
    loft(m,'pads',(0,312,0,453,407),(0,397,0,481,427),(0,452,0,358,354))
    for s in (-1,1):
        block(m,'boots',s*488,143,-297,195,142,199)
        block(m,'violet',s*488,292,-297,219,32,229)
        for i in range(3):
            block(m,'amber',s*(384+104*i),174,-503,36,55,12)
        block(m,'team',s*521,155,329,82,28,42)
        m.limb('pads',(s*633,233,-153,19),(s*635,542,-153,8))
        m.pod('amber',s*635,547,-153,18,22,18)
    # Concave collector and three support struts in a single rotating assembly.
    def point(a,r,h):
        return (cos(a)*r,646+.83*h+.56*r*sin(a),.83*r*sin(a)-.56*h)
    def ring(r,h):
        return [point(-i*pi/16,r,h) for i in range(32)]
    loft(m,'pivot',(0,407,0,260,265),(0,653,0,171,201))
    m.rings('pivot',[ring(0,-80),ring(428,25),ring(841,278),ring(847,328)])
    m.rings('bowl',[ring(847,328),ring(641,187),ring(385,61),ring(0,0)])
    m.rings('rim',[ring(852,307),ring(852,341),ring(818,341)])
    for i in range(16):
        a=i*pi/8
        m.limb('rim',(*point(a,193,-32),16),(*point(a,430,26),21),(*point(a,851,307),13))
        m.pod('lamp',*point(a,848,348),17,17,18)
    for i in range(8):
        a=i*pi/4
        m.limb('rim',(*point(a,69,19),8),(*point(a,385,72),10),
               (*point(a,641,196),11),(*point(a,836,332),9))
    m.pod('lamp',*point(0,0,562),74,69,78)
    for i in range(3):
        m.limb('pivot',(*point(pi/2+i*2*pi/3,773,291),34),(*point(0,0,842),22))
    m.limb('pivot',(*point(0,0,604),104),(*point(0,0,846),71),ribs=10)
    m.limb('lamp',(*point(0,0,563),79),(*point(0,0,613),94),ribs=10)
    return m


def cache():
    m=Sculpt()
    block(m,'boots',0,159,0,680,156,475)
    block(m,'ink',0,272,0,712,83,499)
    block(m,'pads',0,328,0,621,31,437)
    block(m,'boots',0,356,0,518,21,347)
    for s in (-1,1):
        block(m,'violet',s*491,223,-411,99,138,99)
        block(m,'team',s*492,281,-512,64,19,9)
        block(m,'pads',s*693,204,0,36,84,193)
        for j in range(3):
            block(m,'amber',s*735,223,j*83-83,9,16,22)
    block(m,'pads',0,179,-503,109,132,32)
    for i in range(3):
        block(m,'data',0,397+i*61,-76,318,20,192)
        block(m,'edge',0,412+i*61,-76,322,9,197)
    # Fractured stone cap left propped up on the hinge.
    lid=Sculpt()
    block(lid,'ink',0,0,0,677,89,457)
    block(lid,'pads',0,-78,0,586,31,390)
    for s in (-1,1):
        lid.limb('violet',(s*220,-124,-192,28),(0,-124,207,34))
        lid.limb('violet',(s*198,-124,167,21),(0,-124,-198,31))
    lid.limb('ink',(0,-128,-245,12),(0,-128,0,60),(0,-128,248,12))
    for i in range(7):
        x=i*208-624
        lid.pod('rock',x,107,0,216,113+34*(i%3),503+31*(i%2))
        for j in range(3):
            if (i+2*j)%5!=0:
                lid.pod('moss',x+44*sin(4*i+j),178+(i*17+j*53)%66,331-j*349+82*cos(i+j),
                        101+(i*47+j*26)%96,64+(i*19+j*23)%43,177+75*sin(i*3+j))
    for mat,faces in lid.parts.items():
        m.parts[mat].extend([[(x,762+.54*y-.84*z,279+.84*y+.54*z)
                              for x,y,z in face] for face in faces])
    for s in (-1,1):
        for i in range(6):
            x,z=s*(654+i*32),241-i*128
            m.pod('rock',x,83,z,123,105,122)
            m.pod('moss',x,151,z,121,71,100)
            for j in (-1,1):
                m.limb('leaf',(x,109,z,41),(x+j*84,242,z+47,51),(x+j*158,282,z+141,6))
    return m


def mast():
    m=Sculpt()
    loft(m,'pads',(0,0,0,794,617),(0,323,0,589,456),(0,408,0,512,409),sides=8)
    loft(m,'boots',(0,358,0,552,442),(0,417,0,542,423),sides=8)
    loft(m,'ink',(0,414,0,254,246),(0,793,0,146,143),(0,1674,0,79,79),(0,1972,0,9,9))
    for i in range(6):
        r=211-i*25
        y=626+i*205
        loft(m,'pads',(0,y,0,r,r),(0,y+46,0,r-7,r-7))
    for s in (-1,1):
        block(m,'boots',0,153,s*531,197,139,44)
        block(m,'amber',0,196,s*578,119,22,9)
        block(m,'team',0,519,s*237,35,76,12)
        for j in (-1,1):
            block(m,'ink',s*511,143,j*287,116,141,149)
            block(m,'amber',s*555,182,j*436,41,19,13)
        # Paired pennant-shaped vanes taper to points above the bunker.
        m.rings('violet',[[ (s*x+dx,y,z) for dx,z in [(-w,-d),(-w,d),(w,d),(w,-d)]]
                          for x,y,w,d in [(434,586,1,1),(301,881,91,135),(162,1289,48,96),(93,1511,1,1)]])
        m.limb('ink',(s*422,629,14,21),(s*381,920,14,19),(s*97,1480,14,13))
        m.limb('cyan',(s*174,756,0,24),(s*110,1325,0,16))
    m.pod('cyan',0,1957,0,29,39,29)
    for i in range(36):
        a,b=i*pi/18,(i+1)*pi/18
        m.limb('halo',(500*cos(a),0,500*sin(a),13),(500*cos(b),0,500*sin(b),13),ribs=4)
    return m


def pulse_ring():
    m=Sculpt()
    for i in range(24):
        def point(n):
            a=n*pi/12
            return (cos(a)*500,sin(a)*500,0,21)
        m.limb('wave',point(i),point(i+1),ribs=4)
    return m


FIXED = ('legs','shins','case','lining','clamp','wave')
PIVOTS = {103:430,104:0,105:415,106:665,107:665,108:415,109:665,110:0,
          111:0,112:402,113:0,114:421,115:0,116:0,117:0,118:0}


def build(card):
    if card==115:
        return courier()
    if card==116:
        return intercept()
    if card==117:
        return cache()
    if card==118:
        return mast()
    if card==111:
        return dummy()
    if card in (112,114):
        return squad(card==112)
    if card==113:
        return battery()
    if card==110:
        return relay()
    if card==107:
        m=scout('lancer')
        m.parts.update(pulse_ring().parts)
        return m
    if card==108:
        return scout('sapper')
    if card==109:
        return scout('jammer')
    if card==104:
        return drone()
    if card==103:
        pair=Sculpt()
        for role,x,z,yaw in [('eyes',-356,-235,.24),('guide',332,129,-.21)]:
            crew=scout(role)
            place(pair,crew,x,z,.82,yaw)
        return pair
    return scout('ghost' if card==105 else 'jack')


def main():
    lines=['# Generated by scripts/bake-ner-models.py. Forward is -Z.']
    names=[]
    for card,pivot in PIVOTS.items():
        m=build(card)
        print(card,sum(map(len,m.parts.values())),list(m.parts))
        for ink,faces in m.parts.items():
            name=f'ner{card}_{ink}'
            names.append(name)
            offset=0 if ink in FIXED else pivot
            chunks=[]
            for i in range(0,len(faces),12):
                chunks.append(' '.join(str(round(v)) for face in faces[i:i+12]
                                       for x,y,z in face for v in (x,y-offset,z)))
            lines.append(name+' = '+'\n  + '.join('"'+s+' "' for s in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUTPUT.write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    main()
