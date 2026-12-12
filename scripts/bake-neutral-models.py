"""Neutral wildlife, millitiles. Heads and arms use local pivot coordinates."""
from pathlib import Path
from runpy import run_path

# Reuse the Hiveform mesh primitives without regenerating that roster.
tools = run_path(str(Path(__file__).with_name("bake-hive-models.py")))
Sculpt, shield = tools["Sculpt"], tools["shield"]
OUTPUT = Path(__file__).resolve().parents[1] / "models/units/neutral.fpr"


def wildlife(card):
    m = Sculpt()
    scav, bird, bull = card == 100, card == 101, card == 102
    # Rib cage, haunches and overlapping dorsal plates
    h, w = [(425, 245), (635, 199), (549, 480)][card-100]
    m.pod("pelt", 0,h,0, w, w*.84, 478)
    m.pod("pelt", 0,h+48,-192, w+45, w, 316)
    for i in range(0 if bird else 4):
        y = h+60+w*(.8 if i<3 else .48)-i*23
        shield(m, "rust" if i%2 else "scale", 0,y,-261+i*191,w+32-i*14,139,244)
    for s in (-1,1):
        # Digitigrade hind legs, folded hocks, splayed toes.
        m.limb("pelt", (s*w*.45,h,192,108),(s*w*.76,h-31,290,w*.57),
               (s*w*.93,h*.55,142,w*.33),(s*w,132,405,58),(s*w,61,330,53))
        m.pod("legs", s*w,61,300,85,66,117)
        for j in (-1,0,1):
            m.limb("legs",(s*w+j*47,56,237,28),(s*w+j*57,11,140,2))
        if scav:
            for i in range(9):
                z = i*71-336
                for j in range(2):
                    x = s*(35+j*79)
                    y = h+w+51-i*18
                    m.limb("scale" if (i+j)%3 else "rust",(x,y-41,z,42),
                           (x+s*47,y+66,z+87,28),(x+s*78,y+163-i*8,z+223,1))
            for i in range(7):
                z = i*85-342
                y = h+w+26-i*17
                m.sail("rust" if i%2 else "scale",(s*78,y-90,z),
                       (s*(w+127-i*16), y+175-i*16,z+260),
                       (s*w,y-130,z+121),(s*(w-50),y+53,z+48))
        elif bird:
            for i in range(6):
                m.limb("scale",(s*120,h+87-i*19,-312+i*73,64),
                       (s*251,h+226-i*32,-190+i*73,39),
                       (s*(341-i*21),h+348-i*41,122+i*78,2))
            for i in range(4):
                m.limb("rust",(s*188,h+49,43+i*49,29),
                       (s*207,h-38,110+i*49,24),(s*168,h-89,121+i*49,2))
        else:
            for i in range(3):
                shield(m,"scale",s*376,677-i*41,-237+i*249,260,191,259)
                shield(m,"rust",s*376,705-i*41,-237+i*249,213,174,210)
        # Each arm originates at its shoulder. The Raider has a folding sickle.
        arm = "left" if s<0 else "right"
        claw = arm+"Ivory"
        if bird:
            m.limb(arm,(0,0,0,81),(s*232,117,66,105),(s*331,51,-132,97),
                   (s*379,-42,-348,64),(s*355,-171,-465,129),(s*299,-259,-504,80))
            m.limb(claw,(s*362,-197,-449,88),(s*332,-345,-535,56),
                   (s*239,-439,-574,32),(s*118,-493,-547,1))
            m.limb(claw,(s*355,-191,-457,59),(s*247,-239,-546,35),(s*141,-352,-544,1))
            for i in range(3):
                shield(m,arm,s*(318+i*20),34-i*52,-132-i*94,138,109,143)
        else:
            a = 207 if bull else 120
            m.limb(arm,(0,0,0,a),(s*122,-92,38,a*1.1),
                   (s*192,201-h,-117,a*.71),(s*204,41-h,-238,a*.56))
            m.pod(arm,s*204,9-h,-261,a*.86,88,a)
            for j in (-1,0,1):
                m.limb(claw,(s*204+j*a*.5,27-h,-302,a*.245),
                       (s*205+j*a*.56,1-h,-335-a*.52,a*.2),
                       (s*210+j*a*.64,-62-h,-343-a*.77,2))
            for i in range(2):
                shield(m,arm,s*(87+i*59),63-i*131,-i*93,a*1.11,a*.7,a*1.1)
    # Head pivot is the neck, facing -Z. Amber eye clusters sit under bone brows.
    b = 316 if bull else 169
    m.pod("head",0,0,-130,b,b*.82,b*.83)
    m.pod("muzzle",0,-53,-b-113,b*.66,b*.48,b*.61)
    m.pod("jaw",0,-b*.63,-b-96,b*.58,b*.19,b*.52)
    for s in (-1,1):
        m.pod("eye",s*b*.59,9,-b*.71-125,b*.201,b*.119,41)
        m.pod("eye",s*b*.81,36,-b*.51-117,b*.105,b*.087,29)
        m.limb("bone",(s*b*.21,49,-b-110,24),(s*b*.72,73,-b*.65-132,43),
               (s*b*1.28,130,-73,3))
        for j in range(3):
            m.limb("bone",(s*b*.48,-b*.38,-b-113-j*32,b*.095),
                   (s*b*.46,-b*(.83-j*.12),-b-146-j*32,1))
        if bull:
            shield(m,"head",s*122,164,-219,188,123,259)
        else:
            m.sail("head",(s*40,70,-80),(s*244,339 if bird else 200,64),
                   (s*166,60,-69),(s*143,124,-171))
            m.sail("bone",(s*94,117,-103),(s*208,275 if bird else 165,26),
                   (s*154,97,-100),(s*148,132,-149))
        if bird:
            m.limb("head",(s*92,58,-103,97),(s*176,281,-89,60),(s*239,479,-18,1))
            m.limb("bone",(s*102,120,-178,46),(s*187,327,-106,1))
            for j in range(3):
                m.limb("head",(s*87,21-j*48,-192,51),(s*(258+j*31),61-j*55,-68,39),
                       (s*(442-j*22),123-j*62,158,1))
            m.limb("bone",(s*87,-69,-365,25),(s*98,-187,-362,1))
        elif scav:
            m.limb("bone",(s*35,131,-167,58),(s*69,58,-262,41),(s*67,-9,-377,27),(s*32,-79,-425,1))
            m.limb("bone",(s*134,-39,-241,25),(s*57,-36,-352,19),(s*40,-58,-381,1))
        else:
            m.limb("bone",(s*267,77,-117,121),(s*521,73,-164,88),(s*743,133,-218,60),
                   (s*861,241,-262,37),(s*888,412,-298,1),ribs=10)
            for j in range(4):
                m.limb("pelt",(s*(378+50*j),622,17-j*99,125),
                       (s*(451+51*j),449,-81-j*109,63),(s*(462+46*j),250,-128-j*107,1))
    if bird:
        m.limb("tail",(0,0,0,78),(-118,67,266,57),(-326,203,443,39),
               (-529,428,493,42),(-575,621,390,36),(-448,730,308,9))
        m.pod("muzzle",0,-10,-326,66,41,49)
    if scav:
        m.limb("muzzle",(0,0,-303,87),(0,-55,-426,64),(0,-143,-449,3))
        m.limb("tail",(0,0,0,91),(74,4,216,73),(206,68,359,54),
               (330,197,407,42),(367,311,373,26),(344,392,316,2))
        for i in range(3):
            shield(m,"tail",i*68,38+i*21,95+i*101,104-i*12,72,105)
    return m.parts


def main():
    lines = ["# Generated by scripts/bake-neutral-models.py. Nose faces -Z."]
    names = []
    for card in range(100,103):
        for part, faces in wildlife(card).items():
            name = f"wild{card}_{part}"
            names.append(name)
            chunks = [" ".join(str(round(v)) for tri in faces[i:i+12] for point in tri for v in point)
                      for i in range(0,len(faces),12)]
            lines.append(name+' = '+'\n  + '.join('"'+s+' "' for s in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUTPUT.write_text('\n'.join(lines)+'\n')


if __name__ == "__main__":
    main()
