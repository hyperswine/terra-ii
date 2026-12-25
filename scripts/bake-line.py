"""Bake the two human infantry lines. Y up, -Z forward, distances in millitiles.

Keep each material on its moving part. A rifle and its gripping hands move
together, and fabric turns at the collar, independent of the fixed leg stance.
"""
from math import cos, sin, pi
from pathlib import Path
from runpy import run_path

tools = run_path(str(Path(__file__).with_name("bake-armour.py")))
Sculpt, box, plate = (tools[name] for name in ("Sculpt", "box", "plate"))
OUT = Path(__file__).resolve().parents[1] / "models/units/line.fpr"
SIDES = (-1, 1)


def shell(m, colour, x, z, levels, n=10):
    """Horizontal rings let the breastplate and helmet taper at different rates."""
    def ring(y, w, d, shift=0):
        return [(x+w*cos(i*2*pi/n), y, z+shift-d*sin(i*2*pi/n)) for i in range(n)]
    rings = [ring(*spec) for spec in levels]
    m.rings(colour, [ring(levels[0][0], 0, 0), *rings, ring(levels[-1][0], 0, 0)])


def boots(m, heavy, scout):
    for side in SIDES:
        x, z = side*(225 if heavy else 194), side*(143 if scout else 94)
        box(m, "iron", x, z-38, 126, 185, 8, 139, .16, 47)
        box(m, "steel", x, z-127, 119, 92, 72, 167, .23, 33)
        m.limb("iron", (x, 81, z, 93), (x, 421, z-45, 112), (x*.6, 728, 0, 125))
        shell(m, "plate", x, z, [(143,105,100), (301,127,132,-28), (344,109,110,-33)], 8)
        box(m, "plate", x, z-137, 113, 65, 310, 492, .28, 29)
        box(m, "gold", x, z-197, 63, 10, 394, 414)
        shell(m, "plate", x*.85, z*.6, [(470,115,118), (675,144,161)], 8)
        # Twin ammunition pouches sit proud of the side plates.
        for dz in (-63, 63):
            box(m, "iron", side*323, dz, 63, 59, 524, 713)
            box(m, "steel", side*334, dz, 68, 61, 651, 709)
    box(m, "iron", 0, 0, 268, 202, 617, 791, .12, 66)
    box(m, "gold", 0, -201, 91, 27, 675, 755)


def helmet(m, card):
    # The crown has a broad flat landing for the game's real faction relief.
    rep = card < 20
    if rep:
        shell(m, "plate", 0, -48, [(1220,166,165),(1350,243,244),
                                   (1480,237,239),(1580,161,167)], 16)
        box(m, "gold", 0, -52, 114, 159, 1547, 1586, .05, 30)
        box(m, "stripe", 0, -52, 99, 158, 1555, 1594, .08, 24)
        # Carry the enamel over the brow instead of stopping at the badge.
        plate(m, "stripe", [(-86,-279),(86,-279),(92,-172),(-92,-172)],
              1448,1581,.08,(0,66))
        for s in SIDES:
            box(m, "plate", s*142,-242,45,63,1211,1345,.25,18)
        box(m, "iron", 0, -253, 170, 60, 1254, 1448, .17, 40)
        if card == 9:
            for s in SIDES:
                m.limb("gold", (91*s,1361,-264,87),(91*s,1361,-336,85),
                       (91*s,1361,-350,61), ribs=10)
                m.pod("light", 91*s,1361,-351,57,49,23)
        else:
            slit = 83 if card == 8 else 158
            box(m, "steel", 0,-301,slit+18,24,1320,1427,.15,13)
            box(m, "light", 0,-327,slit,10,1342,1408)
        box(m, "steel", 0,-270,88,57,1195,1301,.30,22)
        for x in (-39,0,39):
            box(m, "iron", x,-324,9,8,1210,1255)
    else:
        def wedge(mat, w, depth, lo, hi):
            plate(m, mat, [(-w,88),(-w,-167),(0,-depth),(w,-167),(w,88),
                           (w*.57,166),(-w*.57,166)],lo,hi,.14)
        wedge("iron",213,289,1190,1398)
        if card == 26:
            box(m, "light",0,-291,181,29,1339,1395)
            box(m, "steel",0,-291,197,37,1394,1433)
        else:
            for s in SIDES:
                m.limb("light",(0,1337,-301,34),(s*197,1406,-183,29))
        wedge("steel",250,311,1414,1474)
        wedge("plate",238,309,1450,1579)
        # Ironclad's armoured brow and side rails frame a low sensor strip.
        if card == 25:
            for s in SIDES:
                box(m,"steel",s*182,-15,44,185,1518,1594,.19,28)
            box(m,"stripe",0,-198,168,63,1414,1493,.2,32)
        if card == 28:
            plate(m,"stripe",[(-94,-226),(0,-317),(94,-226),(0,-133)],1452,1561,.06,(0,40))
        plate(m,"stripe", [(-106,117),(-105,-176),(0,-268),(105,-176),
                           (106,117)],1557,1594,.12)
        for s in SIDES:
            box(m,"iron",s*158,-179,37,63,1229,1324,.16,13)
    for s in SIDES:
        x = s*229
        box(m,"iron",x,-29,45,102,1276,1427,.17,29)
        box(m,"gold",x,-55,51,27,1320,1390)
        if card == 7:
            m.limb("steel",(x,1341,21,23),(s*277,1484,132,12))


def shoulder(m, card, side):
    """Rounded guards vs. raked overlapping chevrons, visible from either seat."""
    if card < 20:
        radius = {7:173, 8:259, 9:202}[card]
        if card == 9 and side < 0:
            radius = 128
        x=side*(305+radius*.43)
        shell(m,"gold",x,0,[(963,radius,227),(1022,radius+11,236)],12)
        shell(m,"plate",x,0,[(1022,radius+12,236),(1173,radius*.86,207),
                              (1244,radius*.59,153)],12)
        shell(m,"stripe",x,0,[(1136,radius*.86,202),(1252,radius*.57,130)])
        # A high contrast double band still reads from above on the round caps.
        for dz in (-67,67):
            box(m,"gold",x,dz,radius*.43,12,1249,1264)
        if card == 8:
            box(m,"gold",x,0,19,89,1242,1267)
    else:
        steps={25:2,28:3,26:1}[card]
        for i in range(steps):
            x = 313 + (steps-i-1)*71
            w = {25:269,28:361,26:215}[card]
            outline = [(side*(x+a), b) for a,b in
                       [(-60,-158),(w*.45,-247),(w,-114),(w+12,318 if card==28 else 203),(49,149),(-60,79)]]
            y=969+i*89+(3-steps)*63
            plate(m,"gold" if i==0 else "iron",outline,y,y+40,.045)
            plate(m,"stripe" if card!=25 else "plate",outline,y+39,y+139,.17,(-side*44,-16))
        if card==25:
            box(m,"stripe",side*427,0,63,124,y+105,y+144,.08,26)
        # Matching dagger chevrons on the outer plates.
        for z in (-48,15):
            m.limb("gold",(side*365,y+145,z,12),(side*457,y+145,z-55,12),
                   (side*522,y+145,z-12,10))


def torso(m, card):
    shell(m,"iron",0,0,[(703,237,176),(996,339,230),(1200,267,202)])
    shell(m,"plate",0,-18,[(782,269,203),(1039,378,261),(1146,327,232)])
    shell(m,"gold",0,0,[(1118,324,246),(1168,294,233)])
    shell(m,"iron",0,0,[(1166,298,248),(1226,251,206)])
    box(m,"stripe",0,-254,88,39,939,1085,.15,28)
    box(m,"gold",0,-295,24,12,964,1060)
    box(m,"iron",0,268,225,89,733,1183,.11,39)
    box(m,"stripe",0,332,157,57,862,1151,.14,19)
    for s in SIDES:
        shoulder(m,card,s)
        box(m,"steel",s*171,295,45,87,740,1170,.14,27)
        box(m,"light",s*150,368,31,9,1028,1118)
        m.limb("iron",(s*353,1086,0,124),(s*415,842,-112,113))
    helmet(m,card)
    if card == 9:
        # A raised monocular and a long radio aerial on the loaded side.
        m.limb("iron",(392,1092,179,84),(407,1322,181,72))
        m.limb("plate",(402,1315,308,0),(402,1315,307,94),(402,1315,12,119),(402,1315,-60,100),ribs=10)
        m.pod("light",402,1315,-63,73,73,38)
        m.limb("iron",(156,1090,303,23),(186,1621,359,10))
    elif card == 7:
        box(m,"plate",0,330,170,85,778,1113,.16,29)
        box(m,"light",0,414,95,11,949,996)
    elif card == 25:
        for s in SIDES:
            shell(m,"steel",s*246,288,[(777,84,84),(1243,91,91),(1271,77,77)],8)
            shell(m,"iron",s*246,288,[(1272,50,50),(1288,50,50)],8)

def weapon(m, card):
    """Arms and sights pivot about the firing line at y=1010."""
    scout = card in (9,26)
    tip = 1160 if scout else 758 if card==29 else 865
    for s in SIDES:
        if s == -1 and card in (8,29):
            continue
        wrist = -376 if s == 1 else -576
        m.limb("iron",(s*383,864,-103,103),(s*248,839,wrist+58,89),(s*63,920,wrist,79))
        m.limb("plate",(s*379,857,-170,110),(s*224,868,wrist+37,97),
               (s*173,890,wrist+12,91),ribs=8)
        m.limb("gold",(s*207,876,wrist+29,101),(s*177,884,wrist+18,96))
        m.pod("iron",s*78,922,wrist,81,85,70)
        if s == -1 and card == 7:
            box(m,"light",-247,wrist+85,73,61,951,979)
    box(m,"iron",0,-421,94,207,903,1092,.16,38)
    box(m,"steel",0,-448,103,162,981,1096,.16,26)
    for s in SIDES:
        box(m,"light",100*s,-451,6,107,1007,1037)
    box(m,"iron",0,-396,50,69,780,931)
    if scout:
        m.limb("steel",(0,1158,-298,0),(0,1158,-300,60),(0,1158,-601,65),
               (0,1158,-693,90),(0,1158,-694,0),ribs=10)
        box(m,"steel",0,-416,32,61,1073,1159)
        m.pod("light",0,1158,-695,64,65,16)
    else:
        box(m,"iron",0,-419,45,90,1096,1141)
    m.limb("iron",(0,1010,-526,74),(0,1010,-tip+70,46),ribs=8)
    if card == 25:
        # Ironclad carries a broad, ribbed automatic cannon.
        for z in (-579,-647,-715):
            box(m,"plate",0,z,144,30,898,1122,.18,12)
    else:
        box(m,"plate",0,-626,81,94,951,1072,.24,25)
    box(m,"steel",0,-tip+69,79,68,933,1087,.11,18)
    box(m,"iron",0,-tip,48,5,966,1054)


def mantle(m, card):
    """Pleated cloth and angular vanes, double-sided to read from both seats."""
    if card == 9:
        shell(m,"cloth",0,0,[(1060,321,287),(1153,375,296),(1244,287,270)])
    if card == 8:
        plate(m,"cloth",[(-95,-274),(96,-274),(137,-196),(-102,-196)],293,710,.07)
        return
    panels = {
        7: [(1,220,431,560,200)],
        9: [(-1,210,728,673,231)],
        25: [(1,116,261,470,495)],
        26: [(-1,201,807,649,342),(1,201,807,649,342)],
        28: [(-1,271,749,410,564)]
    }
    for side, start, end, depth, width in panels[card]:
        def seam(i,j):
            t,u=i/4,j/6
            flare=t**1.45
            pleat=(j%2)*(.25+t)*42
            x=side*(start+(end-start)*flare+(u-.5)*width*(.65+t*.35))
            y=1153-t*(603 if card==9 else 719 if card==28 else 841) - t*(208*u if card==26 else 74*cos(u*6))
            z=200+(depth-200)*t+pleat+sin(t*pi)*90
            return x,y,z
        for i in range(4):
            for j in range(6):
                a,b,c,d=seam(i,j),seam(i,j+1),seam(i+1,j+1),seam(i+1,j)
                m.parts["cloth"].extend([[a,b,c],[a,c,d],[a,c,b],[a,d,c]])
            if card != 9:
                m.limb("edge",(*seam(i,6),15),(*seam(i+1,6),15),ribs=4)


def barrier(m):
    """A bowed translucent panel, brass rails and separately pulsed filaments."""
    def point(t,y):
        a=t*1.77
        return -76-682*sin(a), y, 28-682*cos(a)
    last=point(0,534)
    for i in range(12):
        def strip(j):
            t=j/12
            h=sin(t*pi)
            return (point(t,178-66*h),point(t,1180+169*h))
        a,b=strip(i)
        c,d=strip(i+1)
        m.parts["glass"].extend([[a,b,c],[b,d,c],[a,c,b],[b,c,d]])
        for p,q in [(a,c),(b,d)]:
            m.limb("gold",(*p,35),(*q,35))
        if i in (0,11):
            p,q=(a,b) if i==0 else (c,d)
            m.limb("gold",(*p,32),(*q,32))
        if i in (3,6,9):
            m.limb("arc",(*a,10),(*b,10),ribs=4)
        nxt=point((i+1)/12,482+(-1)**i*59+sin(i*2)*51)
        m.limb("arc",(*last,11),(*nxt,11),ribs=4)
        if i in (2,7,10):
            fork=point((i+.37)/12,341)
            m.limb("arc",(*nxt,9),(*fork,8),(*point(i/12,203),2),ribs=4)
        last=nxt
    m.limb("iron",(-390,896,-90,105),(-463,832,-443,78))


# Second formation. Keep one silhouette cue visible from the back of each
# miniature, where the player sees the unit for most of a match.
CORPS = (4,5,6,24,27,29)


def field_head(m, card):
    if card == 27:
        helmet(m, 25)
        for s in SIDES:
            m.limb("steel",(s*117,1260,-256,67),(s*127,1260,-326,68),
                   (s*127,1260,-333,0),ribs=8)
            m.pod("iron",s*127,1260,-331,46,46,13)
        return

    # Dark liner, cheeks and ear defenders below the overhanging brim.
    shell(m,"iron",0,-46,[(1164,113,105),(1240,171,163),(1429,202,184)])
    shell(m,"detail",0,-135,[(1168,81,87),(1246,144,128),(1413,156,134)])
    box(m,"iron",0,-252,148,33,1326,1404,.12,25)
    for s in SIDES:
        box(m,"light",s*78,-283,55,10,1347,1375,.15,6)
        box(m,"steel",s*197,-19,47,93,1248,1419,.17,33)
        box(m,"gold",s*235,-22,25,36,1302,1370)
    if card == 29:
        # The high scarlet service cap projects past the visor like the
        # illustration. Its gold cord catches light above the black peak.
        shell(m,"iron",0,-34,[(1385,231,208),(1407,282,297,-79),(1439,207,188)],16)
        shell(m,"stripe",0,-37,[(1427,202,192),(1526,238,240)],16)
        shell(m,"gold",0,-37,[(1447,224,209),(1473,228,219)],16)
        shell(m,"plate",0,-35,[(1503,225,215),(1571,317,301,-32),
                                (1594,277,273,-32)],16)
        shell(m,"gold",0,-67,[(1564,316,298),(1574,318,303)],16)
        m.pod("gold",0,1496,-276,61,72,25)
        m.pod("light",0,1498,-303,29,42,11)
    elif card == 24:
        # Recruits have an exposed red cap band and a short armoured hood.
        shell(m,"stripe",0,-19,[(1367,214,229),(1451,239,254)],8)
        plate(m,"plate",[(-250,-112),(0,-316),(250,-112),(217,169),
                         (0,235),(-217,169)],1427,1582,.28)
        box(m,"stripe",0,-52,99,127,1559,1594,.12,15)
        for s in SIDES:
            m.limb("gold",(s*181,1451,-177,16),(0,1451,-311,16))
    else:
        br=324 if card==5 else 275
        shell(m,"gold",0,-40,[(1382,br,br+20),(1403,br,br+20)],16)
        shell(m,"plate",0,-40,[(1403,br,br+20),(1455,237,239),
                                (1554,191,185),(1594,155,154)],16)
        if card == 6:
            # Large medical star on the crown and matching back panel.
            for a in (0,pi/3,-pi/3):
                m.limb("mark",(-133*cos(a),1600,-39-133*sin(a),26),
                       (133*cos(a),1600,-39+133*sin(a),26),ribs=6)
        else:
            box(m,"stripe",0,-52,99,132,1574,1596,.08,21)
        # Glasses pushed onto the helmet, with copper housings.
        for s in SIDES:
            m.limb("iron",(s*89,1496,-201,84),(s*89,1496,-275,78),ribs=10)
            m.pod("gold",s*89,1496,-278,68,66,29)
            m.pod("light" if card==5 else "amber",s*89,1496,-303,53,48,15)


def field_pack(m,card):
    box(m,"iron",0,252,211,98,745,1156,.10,39)
    if card==6:
        box(m,"plate",0,325,242,139,733,1195,.11,50)
        for s in SIDES:
            x=s*296
            shell(m,"steel",x,304,[(747,73,73),(800,89,89),(1190,89,89),(1223,58,58)])
            shell(m,"light",x,304,[(840,92,92),(1125,92,92)])
            shell(m,"gold",x,304,[(1181,90,90),(1205,86,86)])
        for a in (0,pi/3,-pi/3):
            m.limb("mark",(-161*cos(a),954-161*sin(a),467,37),
                   (161*cos(a),954+161*sin(a),467,37))
    elif card==5:
        # Coiled hose between the twin pump cylinders.
        for s in SIDES:
            shell(m,"gold",s*176,332,[(634,88,88),(710,119,119),(1208,119,119),(1246,74,74)])
            shell(m,"stripe",s*176,332,[(799,122,122),(1134,122,122)])
            box(m,"light",s*176,451,25,9,853,1067)
        for i in range(3):
            m.limb("iron",(-138,778+i*75,451,34),(0,778+i*75,551,36),
                   (137,778+i*75,454,34))
    elif card in (4,24):
        box(m,"kit",0,351,246,121,759,1131,.13,37)
        box(m,"stripe",0,461,227,25,951,1089,.10,18)
        # A crosswise bedroll and leather straps make the levy recognisable
        # even with the service cap hidden by a health label.
        if card==24:
            m.limb("kit",(-358,1174,341,0),(-355,1174,341,123),
                   (355,1174,341,123),(358,1174,341,0),ribs=10)
            for s in SIDES:
                m.limb("gold",(s*238,1174,341,129),(s*277,1174,341,129),ribs=10)
        else:
            m.limb("steel",(186,930,345,22),(263,1651,401,11))
            m.pod("light",263,1651,401,22,29,22)
            box(m,"light",0,487,89,11,984,1023)
        for s in SIDES:
            box(m,"iron",s*147,475,33,21,762,1110)
            box(m,"gold",s*147,492,38,12,905,957)
    elif card==27:
        for i in (-1,0,1):
            x=i*214
            shell(m,"iron",x,353,[(727,78,78),(806,106,106),(1200,106,106)])
            shell(m,"gold",x,353,[(1132,110,110),(1257,110,110),(1316,64,64)])
            shell(m,"stripe",x,353,[(960,108,108),(1037,108,108)])
            shell(m,"light",x,353,[(1316,39,39),(1330,36,36)],8)
    else:
        # Standard pole is fixed to the officer, only the cloth follows wind.
        m.limb("gold",(341,650,321,27),(341,1836,321,27),(341,1950,321,0),ribs=8)
        m.limb("gold",(304,1778,321,26),(874,1778,321,26),ribs=6)
        box(m,"steel",273,300,104,47,865,1108)


def field_torso(m,card):
    rep=card<20
    tunic="kit" if rep else "stripe"
    shell(m,tunic,0,0,[(704,271,167),(985,330,246),(1156,251,175)])
    shell(m,"plate",0,-57,[(777,224,147),(1050,316,202),(1113,238,156)])
    shell(m,"gold",0,-52,[(1087,291,211),(1121,291,211)])
    shell(m,"stripe",0,5,[(1114,263,211),(1215,293,205)])
    for s in SIDES:
        if card!=29 or s>0:
            m.limb(tunic,(s*331,1068,0,116),(s*395,827,-103,118))
        m.limb("gold",(s*230,1120,-111,27),(s*152,911,-233,21),(s*156,797,-146,20))
        if rep:
            x=s*369
            shell(m,"gold",x,0,[(965,171,199),(1002,181,205)])
            shell(m,"plate",x,0,[(1001,181,205),(1147,165,188),(1201,93,120)])
            if card==6:
                box(m,"mark",x,0,37,98,1193,1215)
                box(m,"mark",x,0,88,31,1195,1218)
            else:
                shell(m,"stripe",x,0,[(1174,101,131),(1215,81,101)])
                box(m,"gold",x,0,22,75,1205,1228)
        elif card==24:
            shell(m,"stripe",s*361,0,[(944,172,185),(1106,159,150),(1170,89,117)],8)
            box(m,"gold",s*361,-7,56,104,1151,1184,.12,18)
        else:
            shoulder(m,26,s)
    if card==27:
        # Oversize brass rounds wrap over the shoulder, visible from above.
        for i in range(6):
            x=-427+i*131
            y=1250-i*83
            z=-146 if i==0 else -303
            m.pod("gold",x,y,z,82,86,91)
            shell(m,"steel",x,z,[(y+54,51,51),(y+101,38,38)],8)
    elif card==29:
        # White-gloved signal arm stays free of the sidearm when it kicks.
        m.limb("plate",(-342,1103,-41,105),(-585,1091,-190,100),
               (-737,1309,-290,78),ribs=8)
        m.limb("gold",(-694,1230,-257,97),(-740,1300,-288,97))
        m.limb("glove",(-736,1306,-284,76),(-820,1439,-349,88),
               (-878,1547,-372,46),(-887,1558,-382,0),ribs=8)
        m.limb("glove",(-809,1419,-341,42),(-750,1481,-382,23))
    else:
        box(m,"stripe",0,-232,80,27,916,1061)
        box(m,"gold",0,-257,24,12,944,1064)
    field_head(m,card)
    field_pack(m,card)

def field_equipment(m,card):
    if card == 6:
        # Scanner with a raised ECG trace. One hand carries the console,
        # the other holds the probe. Triage tilts the whole assembly.
        for s in SIDES:
            m.limb("iron",(s*381,859,-105,94),(s*316,892,-374,108),
                   (s*202,969,-490,78))
            m.limb("plate",(s*380,866,-149,111),(s*311,900,-364,99))
            m.limb("gold",(s*313,918,-347,98),(s*286,930,-391,88))
        box(m,"steel",0,-511,300,173,874,970,.09,45)
        box(m,"plate",0,-514,316,182,944,1018,.06,31)
        box(m,"iron",0,-512,265,145,1010,1037,.09,19)
        trace=[(-211,0),(-117,0),(-60,80),(0,-90),(54,52),(92,0),(213,0)]
        for (a,b),(c,d) in zip(trace,trace[1:]):
            m.limb("light",(a,1045,-512+b,15),(c,1045,-512+d,15))
        box(m,"light",0,-692,159,12,962,995)
        m.limb("steel",(313,959,-412,50),(318,1121,-518,48))
        m.pod("light",318,1123,-520,36,44,38)
        return
    weapon(m,card)
    if card == 4:
        # Paired curved ivory ribs around the standard issue carbine.
        for s in SIDES:
            m.limb("plate",(s*71,1058,-294,30),(s*132,1052,-478,32),
                   (s*75,1040,-718,24))
            m.limb("light",(s*112,1030,-474,19),(s*81,1030,-683,17))
    elif card == 27:
        # Reinforced launcher collar, feed drum and glowing fuse.
        box(m,"steel",161,-501,109,122,850,1116,.14,48)
        for z in (-597,-699,-801):
            m.limb("iron",(0,1010,z+55,148),(0,1010,z-40,148),ribs=12)
            m.limb("gold",(0,1010,z-17,151),(0,1010,z-39,151),ribs=12)
        m.limb("steel",(0,1010,-838,147),(0,1010,-860,120),(0,1010,-861,0),ribs=12)
        m.pod("light",0,1010,-862,67,67,9)
    elif card == 29:
        box(m,"gold",253,-365,123,70,920,998,.14,22)
        box(m,"light",253,-364,96,49,994,1015)


def floodgate(m):
    # A grounded half-width flood barrier leaves the centreline clear
    # for the defender's rifle. Piston heads are visible from the rear.
    box(m,"stripe",-524,-521,404,75,119,866,.05,45)
    box(m,"plate",-524,-532,387,73,268,789,.05,41)
    for x in (-856,-196):
        box(m,"iron",x,-501,100,193,38,143,.1,33)
        shell(m,"gold",x,-525,[(86,94,94),(813,83,83),(902,68,68)],8)
        shell(m,"light",x,-525,[(705,89,89),(759,89,89)],8)
        m.limb("steel",(x,109,-201,54),(x,677,-512,48))
    for i in range(4):
        x=-778+i*129
        m.limb("gold",(x,199,-601,35),(x+92,302,-606,34),ribs=4)
    box(m,"stripe",-524,-605,199,14,429,664)
    box(m,"light",-524,-621,132,11,526,566)


def field_cloth(m,card):
    # The long service coats split at the hips. Leave the arms free to
    # turn towards a target. Short aprons keep the medical pack visible.
    if card in (4,5,6):
        width={4:125,5:226,6:170}[card]
        length={4:237,5:462,6:332}[card]
        for s in SIDES:
            x=s*(318 if card==4 else 250)
            outline=[(x-width/2,-200),(x+width/2,-200),(x+width/2,66),(x-width/2,66)]
            plate(m,"cloth",outline,725-length,736,.15,(-s*48,40))
            box(m,"edge",x,-78,width/2,133,722-length,749-length,.12,10)
        return
    if card==29:
        # Folded command pennant hangs from the crossbar of the fixed pole.
        def flag(i,j):
            return (361+i*79,1771-j*(126+11*abs(i-3)),321+28*sin(i*2)+j*j*3)
        for i in range(6):
            for j in range(5):
                a,b,c,d=flag(i,j),flag(i+1,j),flag(i+1,j+1),flag(i,j+1)
                m.parts["cloth"].extend([[a,b,c],[a,c,d],[a,c,b],[a,d,c]])
            m.limb("edge",(*flag(i,5),13),(*flag(i+1,5),13),ribs=4)
        for i in (0,6):
            m.limb("edge",(*flag(i,0),11),(*flag(i,5),11),ribs=4)
    for side in SIDES:
        if card==27 and side<0:
            continue
        spread={24:305,27:699,29:477}[card]
        def tail(i,j):
            t=i/5
            u=j/6
            x=side*(169+spread*t*.63+(u-.5)*(324+184*t))
            y=1095-t*(800+129*u)
            z=231+393*t+59*sin(pi*t)+51*(j%2)
            return x,y,z
        for i in range(5):
            for j in range(6):
                a,b,c,d=tail(i,j),tail(i,j+1),tail(i+1,j+1),tail(i+1,j)
                m.parts["cloth"].extend([[a,b,c],[a,c,d],[a,d,c],[a,c,b]])
            m.limb("edge",(*tail(i,6),14),(*tail(i+1,6),14),ribs=4)


def main():
    lines=["# Generated by scripts/bake-line.py. Pivots are in the local space of each miniature."]
    names=[]
    def emit(name, m, pivot=0):
        for mat, faces in m.parts.items():
            key=f"{name}_{mat}"
            # Even on a diagonal, a rifle or cape must fit within half
            # the 2400-wide slot. Include the largest idle cloth swing.
            tilt = .078 if pivot == 1150 and name not in ("line8_cape","line26_cape") else 0
            for face in faces:
                for x,y,z in face:
                    extent = abs(z) + abs(y-pivot)*tilt
                    if x*x + extent*extent >= 1199**2:
                        raise ValueError(f"{key} crosses the tile at {(x,y,z)}")
            names.append(key)
            chunks=[' '.join(str(round(v)) for face in faces[i:i+12]
                             for x,y,z in face for v in (x,y-pivot,z)) for i in range(0,len(faces),12)]
            lines.append(key+' = '+'\n  + '.join('"'+s+' "' for s in chunks)+'.')
    for name in ("heavy","light","scout"):
        m=Sculpt()
        boots(m,name=="heavy",name=="scout")
        emit("line_"+name,m)
    for card in (7,8,9,25,26,28):
        for part, sculpt, pivot in [("body",torso,0),("arms",weapon,1010),("cape",mantle,1150)]:
            m=Sculpt()
            sculpt(m,card)
            emit(f"line{card}_{part}",m,pivot)
    for card in CORPS:
        for part, sculpt, pivot in [("body",field_torso,0),("arms",field_equipment,1010),
                                    ("cape",field_cloth,1150)]:
            m=Sculpt()
            sculpt(m,card)
            emit(f"line{card}_{part}",m,pivot)
    m=Sculpt()
    floodgate(m)
    emit("line_gate",m)
    m=Sculpt()
    barrier(m)
    emit("line_guard",m)
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUT.write_text('\n'.join(lines)+'\n')


if __name__ == "__main__":
    main()
