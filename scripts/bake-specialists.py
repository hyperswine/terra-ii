"""Bake the four Network specialists. Local forward is -Z, distances in millitiles."""
from math import cos, sin, pi
from pathlib import Path
from runpy import run_path

tools = run_path(str(Path(__file__).with_name("bake-armour.py")))
Sculpt, box, plate, disc = (tools[n] for n in ("Sculpt","box","plate","disc"))
OUT = Path(__file__).resolve().parents[1] / "models/units/specialists.fpr"


def halo(m, ink, radius, y, thickness):
    arc = [(round(radius*cos(i*pi/16)), y, round(radius*sin(i*pi/16)), thickness)
           for i in range(33)]
    m.limb(ink, *arc, ribs=5)


def chassis(gun):
    # Alternate diagonals move in pairs. Taper the lower shells towards
    # small contact pads so that daylight remains visible under the body.
    legs = [Sculpt(), Sculpt()]
    for s in (-1,1):
        for d in (-1,1):
            m=legs[int(s==d)]
            x,z=s*(743 if gun else 571),d*(635 if gun else 465)
            knee=(x*4//5,698 if gun else 528,z*4//5)
            m.limb("iron",(s*151,684 if gun else 629,d*139,118),(*knee,95),(x,57,z,65),ribs=8)
            m.limb("steel",(s*274,652,d*263,124),(*knee,119),ribs=8)
            m.pod("iron",*knee,142,144,142)
            m.limb("white",(*knee,137),(x,198,z,85),ribs=8)
            m.limb("cyan",(knee[0]+s*56,knee[1]-95,knee[2]+d*96,24),
                   (x+s*53,240,z+d*66,15))
            box(m,"iron",x,z,127,137,10,126,.22,42)
    return {"a":legs[0],"b":legs[1]}


def platform():
    parts=chassis(True)
    base, cap=Sculpt(), Sculpt()
    disc(base,"iron",376,560,821)
    disc(base,"cyan",378,780,818)
    disc(cap,"iron",465,821,1070)
    disc(cap,"white",489,986,1172,.24)
    disc(cap,"steel",301,1160,1198)
    for s in (-1,1):
        x=s*197
        box(cap,"iron",x,122,72,79,1168,1511,.13,22)
        box(cap,"white",x,130,65,55,1290,1554)
        box(cap,"cyan",x,47,23,14,1312,1461)
        for j in range(3):
            box(cap,"iron",s*313,-186+j*78,55,21,1163,1186)
    for mat,z,r in [("iron",-484,213),("steel",-558,177),("gold",-609,139),("iron",-645,99)]:
        cap.limb(mat,(0,967,z+135,r),(0,967,z,r),(0,967,z-14,2),ribs=12)
    cap.pod("gold",0,967,-666,82,82,58)
    halo(cap,"cyan",465,907,17)
    return dict(parts,base=base,cap=cap)


def wing():
    m=Sculpt()
    # Sweep the ivory leading edge back to needle tips and leave a dark
    # channel around the central lens, readable from the board camera.
    for s in (-1,1):
        def skin(ink,points,lo,hi):
            plate(m,ink,[(s*x,z) for x,z in points],lo,hi,.09)
        skin("iron",[(0,-423),(1170,387),(254,258),(0,345)],-52,53)
        skin("white",[(86,-400),(1170,387),(278,88)],39,118)
        skin("steel",[(226,91),(1090,373),(252,226)],43,84)
        skin("cyan",[(350,175),(925,346),(352,207)],85,98)
        skin("steel",[(0,-476),(297,114),(167,346),(0,275)],86,217)
        skin("white",[(0,-486),(146,-161),(0,23)],208,250)
        for j in range(3):
            box(m,"cyan",s*132,95+j*56,52,13,210,228)
        box(m,"iron",s*121,319,86,59,-31,97,.15,21)
        box(m,"cyan",s*121,382,66,12,7,63)
    m.pod("iron",0,12,-304,243,180,235)
    m.pod("gold",0,3,-423,167,141,152)
    m.pod("sun",0,7,-537,93,85,61)
    return {"hull":m}


def node():
    base, links, crystal=Sculpt(),Sculpt(),Sculpt()
    # The links scale vertically with the bob of the crystal. Leave the
    # outer ends inside the tall forked conductors throughout that motion.
    for s in (-1,1):
        for d in (-1,1):
            x,z=s*686,d*565
            box(base,"iron",x,z,166,166,0,122,.09,44)
            box(base,"white",x,z,151,151,110,334,.47,38)
            box(base,"steel",x,z,78,78,320,1035,.21)
            for off in (-56,56):
                box(base,"white",x+off,z,25,61,465,1142)
            box(base,"cyan",x,z,26,67,739,1071)
            links.limb("cyan",*[(x*i/8,954-171*sin(pi*i/8),z*i/8,13) for i in range(9)],ribs=4)
    halo(base,"cyan",335,62,13)
    for i in range(4):
        a=i*pi/2
        def pt(t,h,r):
            return (round(r*cos(a+t)),h,round(r*sin(a+t)))
        crystal.sail("white" if i%2 else "steel",pt(.08,36,384),pt(0,774,0),
                     pt(1.49,36,384),pt(.78,162,272))
        crystal.limb("cyan",(*pt(0,12,362),19),(0,754,0,6))
        crystal.limb("cyan",(*pt(0,15,370),19),(*pt(pi/2,15,370),19))
    return {"base":base,"links":links,"gem":crystal}


def retention():
    parts=chassis(False)
    core, crane, ring=Sculpt(),Sculpt(),Sculpt()
    box(core,"iron",0,0,427,392,566,928,.16,138)
    box(core,"white",0,0,454,385,824,1054,.25,139)
    box(core,"steel",0,0,286,230,1044,1102,.14,54)
    for s in (-1,1):
        box(core,"gold",s*295,-346,63,28,761,832)
        for j in range(4):
            box(core,"iron",s*183,-115+j*72,65,16,1096,1119)
    core.pod("iron",0,816,-358,198,173,131)
    core.pod("cyan",0,816,-457,124,117,72)
    core.pod("iron",0,816,-508,72,72,33)
    core.pod("cyan",0,816,-536,34,34,13)
    box(core,"iron",0,0,47,47,1082,1436)
    halo(ring,"gold",355,0,21)
    box(ring,"cyan",351,0,46,45,-35,35)
    crane.limb("iron",(293,818,-160,99),(584,687,-476,86),(656,483,-831,64))
    crane.limb("white",(330,816,-198,117),(586,698,-475,105))
    crane.pod("steel",582,685,-483,112,109,113)
    for s in (-1,1):
        crane.limb("iron",(656,485,-831,49),(656+s*177,406,-831,42),(656+s*162,257,-831,29))
    box(crane,"steel",656,-831,144,146,66,368,.08,27)
    box(crane,"gold",656,-831,151,153,122,164)
    box(crane,"cyan",656,-979,28,9,184,324)
    return dict(parts,core=core,claw=crane,ring=ring)


def main():
    lines=["# Generated by scripts/bake-specialists.py. Keep material groups rigid."]
    names=[]
    for card,build in [(48,retention),(52,platform),(53,wing),(54,node)]:
        for part,mesh in build().items():
            for paint,faces in mesh.parts.items():
                name=f"spec{card}_{part}_{paint}"
                names.append(name)
                assert all(abs(x)<1200 and abs(z)<1200 for tri in faces for x,y,z in tri)
                chunks=[" ".join(str(round(v)) for face in faces[i:i+12] for xyz in face for v in xyz)
                        for i in range(0,len(faces),12)]
                lines.append(name+' = '+'\n  + '.join('"'+s+' "' for s in chunks)+'.')
    lines.append('meshes = ['+',\n  '.join(f'("{n}",{n})' for n in names)+'].')
    OUT.write_text('\n'.join(lines)+'\n')


if __name__=="__main__":
    main()
