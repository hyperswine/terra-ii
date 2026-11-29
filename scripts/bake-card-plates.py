"""Bake Terra II's mesh illustrations into flat inks for the Portable scene2d HUD.

Run with Python 3 and Pillow from any directory. The game consumes the checked-in plates.
Each five-character record is a solid rectangle; adjacent scanline runs merge
vertically. The two spare bits alongside the ink encode wide x and width values.
"""
import math
from pathlib import Path
import re

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WIDTH, HEIGHT = 92, 56
# Parts with the same stem share the model's original registration coordinates.
SUBJECTS = (
    "truck rep_depot rep_eng rep_registry infantry rep_civdef rep_medic rep_lightinf rep_guard rep_recon rep_mechinf tank rep_coilgun rep_airwing rep_jake fuel_barrel",
    "emp_fwddepot emp_warind emp_salvage emp_explpost emp_levy emp_ironclad emp_vetsquad emp_grenadr emp_storm emp_commisar emp_asltgun emp_railgun emp_ironcol emp_hvyarmor emp_maximlan emp_executrs",
    "net_suprelay net_repconvy net_alloccrp net_maintrly net_drnfleet net_prblattc net_seqinf net_complsqd net_retencrp net_advunit net_mechatrn net_calauto net_fireplat net_survwing net_consnode net_remaindr",
    "ang_anointng ang_sanctmin ang_almoners ang_sustainr ang_acolytes ang_wardens ang_vanguard ang_presordr ang_serphcht ang_sanctgrd ang_asltsrph ang_dominion ang_reckonng ang_celwing ang_revelatr ang_archangl",
)


def load_meshes():
    meshes = {}
    for path in (ROOT / "models").rglob("*.fpr"):
        for name, source in re.findall(r'^(\w+) = ("[\d\s-]+"(?:\s*\+\s*"[\d\s-]+")*)\.', path.read_text(), re.M):
            values = iter(map(int, re.findall(r"-?\d+", source)))
            points = list(zip(values, values, values))
            meshes[name] = [points[i:i+3] for i in range(0, len(points), 3)]
    return meshes


def project(meshes, subject, yaw):
    angle = math.radians(yaw)
    tilt = math.radians(14)
    faces = []
    for part, name in enumerate(n for n in meshes if n == subject or n.startswith(subject + "_")):
        for face in meshes[name]:
            tri = []
            for x, y, z in face:
                if name == "tank_turret":
                    y += 750
                u = x * math.cos(angle) + z * math.sin(angle)
                v = -x * math.sin(angle) + z * math.cos(angle)
                tri.append((u, -y * math.cos(tilt) + v * math.sin(tilt), v * math.cos(tilt) + y * math.sin(tilt)))
            faces.append((part, tri))
    if not faces:
        raise ValueError(subject)
    return faces


def draw_subject(image, depth, faces, cx, bottom, width, height, distant=False):
    pts = [v for _, tri in faces for v in tri]
    left, right = min(v[0] for v in pts), max(v[0] for v in pts)
    top, base = min(v[1] for v in pts), max(v[1] for v in pts)
    scale = min(width / (right-left), height / (base-top))
    for part, tri in faces:
        a, b, c = [(cx+(x-(left+right)/2)*scale, bottom+(y-base)*scale, z*scale) for x,y,z in tri]
        ux, uy, uz = (b[i]-a[i] for i in range(3))
        vx, vy, vz = (c[i]-a[i] for i in range(3))
        nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
        if abs(nz) < .001:
            continue
        sign = 1 if nz > 0 else -1
        light = sign*(-.65*nx-.72*ny+.24*nz)/math.sqrt(nx*nx+ny*ny+nz*nz)
        ink = 3 if distant else (4 if light < -.3 else 5 if light < .08 else 6 if light < .5 else 7)
        if part and not distant:
            ink = 4 if light < -.25 else 8 if light < .30 else 9
        for y in range(max(0,math.floor(min(a[1],b[1],c[1]))), min(HEIGHT,math.ceil(max(a[1],b[1],c[1])))):
            for x in range(max(0,math.floor(min(a[0],b[0],c[0]))), min(WIDTH,math.ceil(max(a[0],b[0],c[0])))):
                dx, dy = x+.5-a[0], y+.5-a[1]
                u, v = (dx*vy-dy*vx)/nz, (ux*dy-uy*dx)/nz
                if min(u,v) >= 0 and u+v <= 1:
                    z = a[2]+u*uz+v*vz + (0 if distant else 1000)
                    if z >= depth[y][x]:
                        depth[y][x], image[y][x] = z, ink


def polygon(image, ink, points):
    """Fill a convex or concave screen-print shape at pixel centres."""
    edges = list(zip(points, points[1:] + points[:1]))
    for y in range(max(0, min(p[1] for p in points)), min(HEIGHT, max(p[1] for p in points))):
        cy = y + .5
        hits = sorted(x + (cy-a)*(u-x)/(b-a) for (x,a),(u,b) in edges if min(a,b) <= cy < max(a,b))
        for left, right in zip(hits[::2], hits[1::2]):
            for x in range(max(0, math.ceil(left-.5)), min(WIDTH, math.ceil(right-.5))):
                image[y][x] = ink


def oval(image, ink, x, y, rx, ry):
    for j in range(max(0,y-ry), min(HEIGHT,y+ry+1)):
        for i in range(max(0,x-rx), min(WIDTH,x+rx+1)):
            if ((i-x)/rx)**2 + ((j-y)/ry)**2 <= 1:
                image[j][i] = ink


# Indices 4, 8 and 9 are shared with the enamel faction crest.
POSTERS = {
    0: "mobile-convoy-mkii", 6: "field-medic", 9: "recon-section",
    25: "ironclad-infantry", 53: "continuous-surveillance-wing", 74: "the-revelator",
    2: "engineering-corps",
    13: "strategic-air-wing",
    22: "salvage-crew",
    32: "iron-column",
    44: "persistent-drone-fleet",
    54: "central-consensus-node",
    62: "radiant-almoners",
    75: "eternal-archangel",
    1: "field-depot",
    3: "civil-registry",
    5: "civil-defence-corps",
    8: "republic-guard",
    14: "commander-jake",
    20: "forward-depot",
    21: "war-industry-depot",
    24: "conscript-levy",
    28: "storm-battalion",
    29: "field-commissar",
    40: "terminal-supply-relay",
    41: "distributed-repair-convoy",
    45: "cascading-probe-lattice",
    46: "primary-sequence-infantry",
    55: "the-remainder",
    60: "the-anointing",
    61: "ministry-of-sanctuary",
    65: "sword-wardens",
    67: "preservation-order",
    73: "celestial-interdiction-wing",
}
POSTER_INKS = (
    "85b9b4", "ffefc4", "498d94", "426467",
    "172536", "383e42", "585739", "93915e",
    "c59b53", "f2cd8c", "895439", "d18b57",
    "faaf75", "b9aa82", "d8b884", "72756b",
)


# Preserve each illustration's light and shadow colors in the 16-ink plate.
CARD_INKS = {
    25: "b2b0ac e4ded2 777d80 505457 191b1e 28282a 37383b 4e4946 ae6d43 e0ae77 41292b 673039 883d42 955c4d 8c8076 d1c4b2".split(),
    53: "51c6cc f7f0db 37acb1 26757e 0c1b1e 163a3f 13636a 198b8e a27022 ffc14d 2c4649 4e8188 71a5aa a6c8c3 d6dfcf f7a120".split(),
    74: "797087 fff4d6 bcb2ba 62566e 241f38 37304e 4b405d 9b8ca4 cb9e75 ffe1a8 676082 50466c d5c8be e5d9d4 f7cc85 f5e9da".split(),
    2: "f8dfb1 e2c7a2 b1b9b9 93a3ab 18222e a68b65 698baf 6085ad b38e52 ffdda1 5783af 96763c 905b30 616057 3c6486 353a38".split(),
    13: "fbd571 edb442 ea9827 ab8e4a 18222e 917640 606c4c 386663 b38e52 ffdda1 414e34 235353 1d5255 1c4c4d 1a4e51 14383a".split(),
    22: "e2c99d c2a182 b08664 6d7f97 18222e a86637 677284 a43f1f b38e52 ffdda1 813923 654736 642f1f 4a3932 402c23 311e19".split(),
    32: "f4d3a3 cbac8f c9885f 7e8189 18222e f1682a d35e2c 686462 b38e52 ffdda1 c54c23 b74a26 b54925 564e47 56392f 26292b".split(),
    44: "f9e7cd f4d9b1 e8d8cb c6cbbf 18222e ee904c e07448 b39692 b38e52 ffdda1 677b7e da6534 655d60 446e77 426d76 2d343c".split(),
    54: "f0d7bb dfbb8f 999e9b 93756e 18222e 5f6f86 4c6983 435a73 b38e52 ffdda1 714030 384558 2b3e53 2b3340 25384a 1c222b".split(),
    62: "f8deb4 e5c79d d5ac88 a2a0bd 18222e c07e62 957b98 7472b0 b38e52 ffdda1 7b537c 604a8a 503e98 48399c 453491 382a67".split(),
    75: "fae1bd e8c8af e8b395 bbadb7 18222e de8e8a ac92a0 8d85a6 b38e52 ffdda1 91698f 706494 57548d 393b76 282e72 242966".split(),
    1: "cfb680 ac9566 a78142 697e6d 18222e 8e6d35 6b693b 4e685d b38e52 ffdda1 66522c 4a4e35 37453b 254e58 204953 21312f".split(),
    3: "f3c673 c89a53 bf8542 857e4f 18222e aa6d30 826b37 65704a b38e52 ffdda1 7b5527 615127 4a4429 2c4a4c 27352f 1f2623".split(),
    5: "d3ab62 b38d47 9a7b3b a36a23 18222e 726a32 636b37 855115 b38e52 ffdda1 654d21 524e2f 4e3b1d 254b4f 293a34 272a21".split(),
    8: "e8c57f bca666 a89250 898e6b 18222e 8f7d3c 7b763a 646f4c b38e52 ffdda1 645f32 4e5739 3a4f43 2a5258 274e53 1e3536".split(),
    14: "e2c592 b6a881 bb9150 898e71 18222e a27538 80713a 6b6c49 b38e52 ffdda1 436c6c 6c5631 515036 38473a 1a505e 1d3636".split(),
    20: "fadcbc ecc7a9 d9ad97 9c9ca6 18222e 9b898e 788ca7 6f88a7 b38e52 ffdda1 9b6e5d 776f7a 884033 5d5c67 513d36 452d29".split(),
    21: "f6983b e7763d d46a3b d95822 18222e cf4619 b64929 9a4329 b38e52 ffdda1 a32f1b 8c281c 77251c 5f231b 5a1b16 321813".split(),
    24: "e4c0a3 bc937a be7851 807471 18222e 8e5b41 616064 953b2a b38e52 ffdda1 8f2920 6e4330 702a21 543d32 463027 39221b".split(),
    28: "f4e3c9 dbcebb b9afa3 969da1 18222e 958379 757f86 617480 b38e52 ffdda1 5b6d78 6f5f58 6c3f37 423e3d 661a1c 2f1d1b".split(),
    29: "d2956e b36142 c9452c 7c4431 18222e b82f24 9b2d25 582f25 b38e52 ffdda1 9a2220 851e1c 7a1b1a 601d19 6c1515 2f1a16".split(),
    40: "f6e1b6 eeca89 ccc19d 81ab98 18222e be7e2a 6a8069 2d7675 b38e52 ffdda1 644d23 2c4841 1e5352 1c2926 0e585a 0f2b2c".split(),
    41: "e7d3a4 e0bb7e cf9453 7bad9f 18222e 668f7e 4f796d 84633e b38e52 ffdda1 5a5342 40544a 3a3a33 276f6d 246f6e 293332".split(),
    45: "c2c68c 98975c 2faca1 36857c 18222e 5b704f 326e67 206764 b38e52 ffdda1 345143 1d4f4e 144a4c 203027 123232 0c1e1e".split(),
    46: "f5d28a e0b45b d79c3a d48523 18222e 689e88 60866c 3f7865 b38e52 ffdda1 786539 485641 2f4d40 186f65 1b4942 17201d".split(),
    55: "e6cb8a a0bc90 9ca273 6f9c7d 18222e 52a691 469784 348374 b38e52 ffdda1 4c6a53 207069 1a6e68 474a31 293d31 1d1f17".split(),
    60: "fad7bd f0c1a0 d2a3a9 e5a268 18222e c88b7e c1766d a46e82 b38e52 ffdda1 9b4f78 7d466c 742f75 632c66 5f2767 4f1f5b".split(),
    61: "fcdaaa f8cd9c ebbe9e f2ba73 18222e e39d60 c79385 b87568 b38e52 ffdda1 a15d6b 934b6a 7b466a 753b7c 713273 4f2646".split(),
    65: "fbe0bc edbe9f d5a197 c38892 18222e c1767f a27292 9c5775 b38e52 ffdda1 7e5172 7f3f75 713080 592f5d 5c2571 4a1e60".split(),
    67: "fcddae f7d38d e0a96a d4885a 18222e c2705c 9c6764 8c44a1 b38e52 ffdda1 8a4752 6a4064 653269 612a71 551f66 451d4f".split(),
    73: "fbd295 f0ba8e e19d81 c77a8b 18222e b46394 a05094 7c407d b38e52 ffdda1 662e77 59276d 451f5a 2f1442 2a113c 270e3c".split(),
}


def poster(card):
    with Image.open(ROOT / "art/cards" / (POSTERS[card] + ".png")) as source:
        small = source.convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    palette = Image.new("P", (1, 1))
    palette.putpalette(bytes.fromhex("".join(CARD_INKS.get(card, POSTER_INKS))))
    indexed = small.quantize(palette=palette, dither=Image.Dither.NONE)
    return [list(indexed.crop((0, y, WIDTH, y+1)).tobytes()) for y in range(HEIGHT)]


def grenadier(image):
    # Faceted helmet, flared gorget, brass bandolier and a raised signal grenade.
    def shape(ink,*points): polygon(image,ink,points)
    shape(4,(10,56),(14,39),(26,33),(34,30),(32,21),(34,11),(43,6),(53,7),(61,14),(60,22),(55,31),(66,36),(73,31),(78,33),(82,43),(70,55))
    shape(6,(13,55),(19,39),(32,34),(42,39),(38,56))
    shape(7,(16,44),(21,37),(31,34),(34,38),(26,44))
    shape(5,(31,55),(36,37),(49,34),(64,40),(63,55))
    shape(8,(34,51),(39,54),(61,37),(56,34))
    for x,y in ((39,47),(45,42),(51,38)):
        shape(4,(x-2,y-2),(x+1,y-4),(x+4,y+1),(x,y+4))
        shape(9,(x-1,y-2),(x+1,y-3),(x+2,y),(x,y+1))
    shape(5,(34,22),(57,17),(58,25),(53,32),(44,36),(36,31))
    shape(8,(39,22),(59,18),(58,22),(43,26))
    shape(9,(44,23),(55,20),(51,23))
    shape(4,(32,19),(35,12),(42,7),(52,8),(60,14),(61,18),(35,23))
    shape(7,(35,17),(39,11),(44,9),(53,10),(56,13),(45,13))
    shape(6,(48,27),(56,24),(54,29),(48,32))
    shape(7,(63,44),(67,39),(74,34),(78,37),(77,42),(69,48))
    oval(image,4,75,30,5,7); oval(image,8,74,30,3,5)
    shape(4,(72,24),(73,21),(78,21),(79,23),(77,25))
    shape(9,(71,27),(75,25),(76,27),(72,29))


def illustration(meshes, subject, card):
    # Poster ground, mountain silhouettes and a low sun. Reserve the strongest
    # contrast and the fourth through ninth inks for the foreground subject.
    if card in POSTERS:
        return poster(card)
    image = []
    horizon = 38 if card % 20 in (13, 14) else 40
    sun = 18 if card % 3 else 72
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            far = horizon - 4 - abs((x+card*3)%49-24)*.43
            near = horizon + 2 - abs((x+card)%65-32)*.26
            ink = 1 if (x-sun)**2 + (y-13)**2 < 110 else (10 + y // 4 if y < 20 else 0)
            if y > far: ink = 2
            if y > near: ink = 3
            if y > horizon+5: ink = 2 if x+y*3 < 198 else 3
            row.append(ink)
        image.append(row)
    if card == 27:
        grenadier(image)
        return image
    depth = [[-1e6]*WIDTH for _ in range(HEIGHT)]
    angle = {0: -130, 5: 22, 9: -32, 27: -28}.get(card, (32,-37,53,-54)[card%4])
    faces = project(meshes, subject, angle)
    if card in (0,4,5,15,26,44,47,68):
        draw_subject(image, depth, faces, 17, 41, 26, 25, True)
    draw_subject(image, depth, faces, 50, 53, 79, 48)
    return image


def press_mark(image, faction):
    """A small enamel tab and a two-ink device, inside both portrait crops."""
    def shape(ink, *points):
        polygon(image, ink, [(73+x, y) for x, y in points])

    shape(8, (0,0),(12,0),(12,10),(6,14),(0,10))
    shape(4, (1,0),(11,0),(11,9),(6,12),(1,9))
    if faction == 0:  # Republic pilot roundel
        oval(image, 9, 79, 5, 3, 3)
        oval(image, 4, 79, 5, 1, 1)
    elif faction == 1:  # Imperial double chevron
        for y in (2, 6):
            shape(9, (2,y+2),(6,y),(10,y+2),(10,y+4),(6,y+2),(2,y+4))
    elif faction == 2:  # Network circuit trace and terminals
        shape(8, (3,3),(5,3),(5,5),(9,5),(9,8),(7,8),(7,6),(3,6))
        for x, y in ((3,2),(7,7)):
            shape(9, (x,y),(x+2,y),(x+2,y+2),(x,y+2))
    else:  # Silver Angel four-point star
        shape(9, (6,1),(7,4),(11,5),(7,6),(6,10),(5,6),(1,5),(5,4))


def encode(image):
    active, rectangles = {}, []
    for y, row in enumerate(image + [[]]):
        spans = {}
        x = 0
        while x < len(row):
            end = x+1
            while end < len(row) and row[end] == row[x]: end += 1
            key = (x, end-x, row[x])
            if row[x]: spans[key] = active.pop(key, y)
            x = end
        for (x, w, ink), start in active.items():
            values = (x%64, start, (w-1)%64, y-start-1, ink+16*(x//64)+32*((w-1)//64))
            rectangles.append("".join(chr(48+n) for n in values))
        active = spans
    return "".join(rectangles)


def main():
    meshes = load_meshes()
    lines = ["# Generated by scripts/bake-card-plates.py from the game meshes and poster art."]
    for index, color in enumerate(POSTER_INKS):
        rgb = tuple(round(v * 1000 / 255) for v in bytes.fromhex(color))
        lines.append(f"posterInk {index} = {rgb}.")
    lines.append("posterInk other = posterInk 4.")
    for card in POSTERS:
        lines.append(f"hasPoster {card} = True.")
    lines.append("hasPoster other = False.")
    for card, colors in CARD_INKS.items():
        for index, color in enumerate(colors):
            rgb = tuple(round(v * 1000 / 255) for v in bytes.fromhex(color))
            lines.append(f"cardInk {card} {index} = {rgb}.")
    lines.append("cardInk id index = posterInk index.")
    for faction, names in enumerate(SUBJECTS):
        for index, subject in enumerate(names.split()):
            card = faction*20+index
            image = illustration(meshes, subject, card)
            press_mark(image, faction)
            data = encode(image)
            chunks = [data[i:i+160].replace("\\","\\\\") for i in range(0,len(data),160)]
            lines.append(f"plate {card} = " + '\n  + '.join('"'+s+'"' for s in chunks) + ".")
    (ROOT/"src/cardplates.fpr").write_text("\n".join(lines)+'\nplate id = "".\n')


if __name__ == "__main__":
    main()
