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
    "emp_fwddepot emp_warind emp_salvage emp_explpost emp_levy emp_ironclad emp_vetsquad emp_grenadr emp_storm emp_commisar emp_asltgun emp_railgun emp_ironcol emp_hvyarmor emp_maximlan emp_executrs emp_gunship",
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
    76: "forcefield-pylon",
    77: "throne-of-dawn",
    119: "horizon-bastion",
    36: "imperial-gunship",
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
    4: "republic-conscript",
    7: "light-infantry",
    10: "mechanised-infantry",
    11: "combined-arms-battalion",
    12: "coilgun-battery",
    15: "fuel-dump",
    23: "exploitation-post",
    26: "veteran-assault-squad",
    27: "grenadier-corps",
    30: "assault-gun",
    31: "railgun-battery",
    33: "heavy-armour-division",
    34: "lt-maximillan",
    35: "the-executors",
    42: "standing-allocation-corps",
    43: "deterministic-maintenance-relay",
    47: "terminal-compliance-squad",
    48: "sequential-retention-corps",
    49: "deterministic-advance-unit",
    50: "secondary-sequence-mechatron",
    51: "calibrated-response-automaton",
    52: "distributed-fire-platform",
    63: "the-sustaining",
    64: "strike-acolytes",
    66: "glorious-vanguard",
    68: "seraphic-cohort",
    69: "sanctuary-guard",
    70: "assault-seraph",
    71: "assault-dominion",
    72: "holy-reckoning",
    80: "brood-pool", 81: "biomass-vat", 82: "mutator-structure",
    83: "brood-genetic-splicer", 84: "swarmlings", 85: "roach-brood",
    86: "acid-spitters", 87: "burrower-cluster", 88: "synaptic-cluster",
    89: "ravager-pack", 90: "chitin-crusher", 91: "acid-rain-cluster",
    92: "locust-wing", 93: "the-mother", 94: "roach-master", 95: "apex-dragonflier",
    100: "scavengers", 101: "raiders", 102: "brutes",
    103: "spotter-team",
    104: "recon-drone",
    105: "ghost-sniper",
    106: "analyst-jack",
    107: "emp-lancers",
    108: "saboteur",
    109: "signal-jammer",
    110: "covert-relay",
    111: "dummy-emplacement",
    112: "shade-operatives",
    113: "pulse-battery",
    114: "ghost-marksmen",
    115: "courier-wing",
    116: "signals-intercept",
    117: "dead-drop",
    118: "ecm-mast",
    120: "parts-caravan",
    121: "workshop",
    122: "scrap-press",
    123: "winch-rig",
    124: "overclock-bench",
    125: "assembly-line",
    126: "spring-drone",
    127: "tinker-militia",
    128: "rivet-gang",
    129: "calibration-crew",
    130: "patchwork-walker",
    131: "breaker-ram",
    132: "mining-crab",
    133: "gauge-battery",
    134: "geared-survey-wing",
    135: "master-lucas",
    136: "polished-walker",
    137: "deep-core-crab",
    138: "salvage-frame",
    139: "grand-walking-engine",
}
POSTER_INKS = (
    "85b9b4", "ffefc4", "498d94", "426467",
    "172536", "383e42", "585739", "93915e",
    "c59b53", "f2cd8c", "895439", "d18b57",
    "faaf75", "b9aa82", "d8b884", "72756b",
)


# Preserve each illustration's light and shadow colors in the 16-ink plate.
CARD_INKS = {
    76: "edc2a2 cf9a9a df8d6c ae8ec1 4a3153 d6844f e6d5ff 9482c1 ac69da f5d690 ac789b b9766c a06998 a76956 8a585e 75424c".split(),
    77: "f3c286 eaa66e ea9683 cf9375 4a344d c78267 b178b3 b1788a eac060 ffdf9c 926089 815482 6d467a 5c386b 512d5e 39214a".split(),
    119: "7b9bd0 5c7bd4 7869aa 3666bb 715495 3f5393 43daff 2d56a3 4d4588 eb9b36 4b3176 2b2e63 21386e 1d305f 19274d 171e43".split(),
    80: "d8e4b3 b7ca9e 98aca0 84957e 152516 6c7c65 59684c 344940 649749 ccef83 9b992f e8be51 78791f 525620 373c17 1c2112".split(),
    81: "c8b28f af9a7d b18955 898680 152516 a76f2f 837057 6f6b61 649749 ccef83 825426 64523c 555144 504330 4a351f 2f281b".split(),
    82: "d8d99a b9ba8e ada692 92a07d 152516 8e927c 86856f 727e63 649749 ccef83 676e55 616144 4e5a40 41462d 323e28 202615".split(),
    83: "d7da88 b2b06a a89262 848d4e 152516 837848 7c663a 5c6440 649749 ccef83 595232 534321 3b402d 362d18 25281c 1b180f".split(),
    84: "ddba91 bc9b79 b38d6b 958877 152516 9c795c 8b7158 776b5a 649749 ccef83 755743 655443 575142 4f4537 463429 28231c".split(),
    85: "b8a07c 897761 82674c 66635c 152516 73533c 5f503f 52514f 649749 ccef83 4e4941 58402d 483c2f 3f372e 2f281f 201913".split(),
    86: "b3a36a 8c7b66 906a5b 65675c 152516 7b584c 64544f 4f534e 649749 ccef83 5c443c 4d423f 403935 353936 2d2521 1d1714".split(),
    87: "dcbd9d cfa079 d98e54 aa8c78 152516 c97940 b27247 8b6f5f 649749 ccef83 945c37 884d29 714b33 59493a 5b331c 37261c".split(),
    88: "ab9c5a 887d4f 6a6948 5e5533 152516 4c5037 3f4f3c 3a4331 649749 ccef83 363a28 31301d 232e23 212214 171e16 10120a".split(),
    89: "e9b28a cf977d ca8a70 a6877b 152516 ba735a 9f7164 836a5f 649749 ccef83 aa543f 9c4431 76483b 554d3d 4c3a2b 41261c".split(),
    90: "d9c1ac b6a193 9b887d 8c7464 152516 80644d 675c52 5d4c3e 649749 ccef83 574231 484137 43382d 403125 332f26 2b231a".split(),
    91: "b9a672 988366 836f59 7c5a33 152516 66594e 595757 524d49 649749 ccef83 58432d 48423d 3e3c3d 3e3328 323131 2a241d".split(),
    92: "cfae89 b0917b ad815f 837d7e 152516 a06c47 7d6c63 686768 649749 ccef83 74553d 555350 64432e 4d4136 3e3c37 2a1e14".split(),
    93: "f5d6a2 d4ac7a c09261 a68859 152516 a1794f 966c42 7c633b 649749 ccef83 6e5333 65492b 514429 4a3620 3c3120 2d2316".split(),
    94: "dcb99b bda088 ac8e74 938474 152516 8a7663 816851 6c6154 649749 ccef83 615241 5a4836 4c4639 443c30 3a3227 261f17".split(),
    95: "f3d89a e1bf8e d7ad89 bfa888 152516 b99b86 b18f7a 998a7e 649749 ccef83 907e77 897468 736e70 6c5e58 565a65 483e34".split(),
    36: "d5b4b6 b99ba9 a28a9e a77476 18222e 867385 747294 6e657c b38e52 ffdda1 775a63 5b5771 664144 47465a 3c3338 2b2122".split(),
    0: "ded1cd caab90 8fa8c9 a78e78 18222e 9a7c60 69819e 7d6754 b38e52 ffdda1 765639 60564e 4a5359 533e2a 383a3b 2a241f".split(),
    6: "d9c7ad 9cc0e0 c09b76 8999a3 18222e b57e54 98785a 72736e b38e52 ffdda1 8a5c35 665946 61452c 40423e 3a332b 28241f".split(),
    9: "dbd7db c9b6a7 99b8e1 78aeea 18222e c59569 a08c7b 6691b6 b38e52 ffdda1 8f7255 855f38 5b5d59 58432c 3a3e42 292623".split(),
    25: "dcc0be bfa7b2 b5959a 928eae 18222e a77a79 857787 6e6f8f b38e52 ffdda1 7a5559 5e535e 494552 5e2a2d 372c2f 231d1f".split(),
    53: "dbd4c2 a1b1ba 859daf 6a95b0 18222e 6c8496 59809b 487695 b38e52 ffdda1 4a6275 3b5c76 2d5976 344149 233948 172d3d".split(),
    74: "efd3d0 d3b2bd af95b3 9882a6 18222e 877399 656798 50507a b38e52 ffdda1 464266 35436b 303658 292b46 1b243c 151729".split(),
    2: "dfd6cc c5bbb0 bca68d b08d65 18222e 88a5bf 5c9edd 6786a2 b38e52 ffdda1 8c7253 835e37 63625c 3c647c 604428 332f29".split(),
    13: "f1c893 dcaf86 d29b6b a69389 18222e a77c5f 7f7878 566e87 b38e52 ffdda1 59574d 35556e 225780 1d4764 0b4974 033a62".split(),
    22: "c0b1b3 a5979b a08984 888593 18222e 9a6f5a 7d7277 6c666e b38e52 ffdda1 734b3c 554747 60302c 3e3433 332826 261615".split(),
    32: "ead1bf d1b5af c6a297 a599a3 18222e b37e73 908087 787487 b38e52 ffdda1 7c5f5a 5d5b6a 5a4d51 603b39 3a373e 211d1f".split(),
    44: "e7c2a5 c9aaa1 b49a98 d0846b 18222e 958596 7d839d 5e7d9f b38e52 ffdda1 bd6353 7d6478 596484 386c8e 345d80 294058".split(),
    54: "9eb7d2 7995bd 6f84b0 5380af 18222e 5673a2 4e6893 3c6596 b38e52 ffdda1 3a5986 365078 2b4f7c 284670 233c62 1b2e4b".split(),
    62: "f0d7dc d9bace cfa8b2 b7a2cb 18222e b294b0 aa879e 907fa9 b38e52 ffdda1 856d8b 7d5e6d 645a7c 5e4754 48415e 352b3c".split(),
    75: "e9d4d7 cfbccd bfadc4 aba4c7 18222e a398ba 9a8cab 8a89b7 b38e52 ffdda1 8480a8 7d79a2 797092 696c98 5b5b80 42415e".split(),
    1: "cfbeb3 ba9975 829bba a17a50 18222e 88725b 796d60 55708d b38e52 ffdda1 7b542c 66533a 504c46 523a21 3f3528 282827".split(),
    3: "e5d1bb cfa67a 96b1c6 909597 18222e b87d4a 9e7952 77766d b38e52 ffdda1 8e5c2d 675947 614428 394447 323534 26241f".split(),
    5: "d2c6bd 9cb8d7 b49e87 739cce 18222e aa835f 907b64 6d777e b38e52 ffdda1 805a37 685640 504f49 533c24 42382a 2b2822".split(),
    8: "f2d7bb e5bb98 c4bbb6 88bddf 18222e cea27d b09d8a 6f9cc1 b38e52 ffdda1 b07f57 867b6d 3e7bb0 7c6144 66472e 2f3e49".split(),
    14: "d2c5bb c19d77 a0a0a4 759cd0 18222e ad7c4d 927858 74736f b38e52 ffdda1 845d34 675947 62482c 444747 3f392f 2d281f".split(),
    20: "dcbec1 c0a3ae b69094 928aa9 18222e ac736d 887381 6e6e8f b38e52 ffdda1 7e5756 5d5467 653839 453d49 3a3139 2e2025".split(),
    21: "eda660 d18159 c16d49 9d6754 18222e aa5432 8a503c 744d42 b38e52 ffdda1 684237 8b2b1f 672d22 532d24 382622 24110f".split(),
    24: "d9c0b5 b89f99 b48775 918082 18222e a66149 836055 685756 b38e52 ffdda1 7b3d30 762420 57302b 433839 3a2825 301715".split(),
    28: "b5abaf 948f99 907e7d 757889 18222e 7e6460 6a6269 5b5963 b38e52 ffdda1 5b4848 48454e 533031 3a383e 332d30 261d1e".split(),
    29: "ccd2db 9eb1c9 7f97b4 a0715f 18222e 776b68 506b8b 9d3534 b38e52 ffdda1 722c29 544b4b 542c29 3f3c3f 342b2b 261515".split(),
    40: "bcb7a6 938d7a 508ca8 457893 18222e 62645c 39647c 205e7e b38e52 ffdda1 384950 1c4860 0f4a69 0b3f5c 10364a 0c2432".split(),
    41: "b8af9f ad8a6a 6a99a9 54808f 18222e 936b4b 6b655f 376777 b38e52 ffdda1 664c37 4e463f 3d3d3b 26424c 292e30 1e2020".split(),
    45: "8ba7a9 6c8286 3a86a3 37728e 18222e 48616b 305f79 225f7b b38e52 ffdda1 20526c 2d4551 1d445b 143f57 153141 101d26".split(),
    46: "b4b09e 898479 5193ab 4d768a 18222e 5b6060 305c73 494641 b38e52 ffdda1 34424a 22485c 203b4a 2f2e2c 202a2f 132129".split(),
    55: "adb3b7 6ca0ba 718a9a 5286a2 18222e 62727c 4e7084 3d728d b38e52 ffdda1 38647c 43545e 335162 234f65 233e4c 18262d".split(),
    60: "e7c1d3 c79cc3 b88bb6 a283b3 18222e 9775ad 957086 7d6696 b38e52 ffdda1 70588a 71556f 5b4d77 534266 463d63 332d49".split(),
    61: "e1cfd3 c4b6c2 b9a6ab 9fa3c7 18222e a096aa 99888e 8186a6 b38e52 ffdda1 7e7484 776770 60637c 594d5b 474656 322f3a".split(),
    65: "f1d6d8 debbcb d7aabe bda4c3 18222e c092ae b08da7 9c86af b38e52 ffdda1 9f7390 8a6f96 756997 735a85 6e4974 493a63".split(),
    67: "efd8e4 d7b7d2 cba1c4 b398ba 18222e b185aa 9d7faa 8773a3 b38e52 ffdda1 815f86 6c5886 564e80 4c3c64 38375e 2d2545".split(),
    73: "e7bfc6 c099b4 a883a8 9176a0 18222e 826993 765e89 645480 b38e52 ffdda1 574a74 51436c 473f67 433b63 3c365c 312e51".split(),
    4: "e4cdb6 d0a67f adb2ba 63a5ec 18222e af855f 7e7672 875c36 b38e52 ffdda1 6c533d 554b45 394759 303a45 252c33 3dcfd9".split(),
    7: "e0d5c2 d5b184 a5c2d5 83b7da 18222e a98e6b 70878c 886f4f b38e52 ffdda1 656d6f 755832 5b554a 425b67 353935 3dcfd9".split(),
    10: "d9cbc2 c9a880 a1aec1 71a5e4 18222e b18a5d 988368 6286b2 b38e52 ffdda1 8c683f 77614a 69594b 525860 4f3e2e 32261d".split(),
    11: "e4c9af b7bcc9 c0a48a 83a3cd 18222e b18e6e 9c8775 6b89ae b38e52 ffdda1 97704a 816c58 666568 6b4f33 4d4944 3b2f23".split(),
    12: "e0d4cb d3b48e aabacd 83afdb 18222e a49377 5f90c1 927549 b38e52 ffdda1 786b55 65645c 466c87 5e4d34 444a4b 37352d".split(),
    15: "ddc1af c49d78 a59da3 759ac7 18222e 9d7c60 717884 88633e b38e52 ffdda1 745d48 665950 4f565d 5a442b 404040 2f2820".split(),
    23: "e3c1b3 c7a4a5 b18f99 b87673 18222e 927582 6e6d90 8a554e b38e52 ffdda1 5c5360 6d2b29 474860 3a2f34 3f1a1c 231c20".split(),
    26: "d1b9bb b19097 957784 905a4c 18222e 765852 655357 5b4746 b38e52 ffdda1 5c3e3a 612e2b 41302f 322929 2a211f 1e1616".split(),
    27: "cba7ad ad8795 a5737d 7c6f92 18222e 93585b 745764 5d5065 b38e52 ffdda1 76373c 722228 4c2e32 392f36 2e2224 241314".split(),
    30: "d8d2d4 bbbbc4 c1aca1 84aad6 18222e a7938a 628fc2 8f746b b38e52 ffdda1 766c6b 58697d 565354 514543 5e2f30 2a282a".split(),
    31: "d2baca ab9fbc a18d9b 7d89bd 18222e 867887 7c6262 5c668e b38e52 ffdda1 5c494b 474350 483032 302c32 272226 1a1518".split(),
    33: "ded2ce c6aea0 98b9e0 92a1b6 18222e aa9087 948685 5f85b0 b38e52 ffdda1 856c68 6a6668 744847 415e85 4a474f 352e2e".split(),
    34: "c4ae9d a58f87 827c88 bb623a 18222e 8d5d48 5d6a85 63504f b38e52 ffdda1 9f3125 6e2a1f 54382e 541c18 372825 291412".split(),
    35: "c2a098 a57f82 9c6a64 73657b 18222e 804a44 63484c 4a3c42 b38e52 ffdda1 672226 4b1f22 382224 2b2529 241c1d 1b1212".split(),
    42: "969892 4a94ab 6d7679 3e758e 18222e 676159 465f6f 2e5d75 b38e52 ffdda1 474847 314553 1f4459 2a3338 163243 151f24".split(),
    43: "b49f6a 548599 65685e 346680 18222e 565344 395260 264e63 b38e52 ffdda1 353c3a 213946 143546 192529 0f232c 0a1d27".split(),
    47: "b1b1a0 8b8981 5389a6 6d6961 18222e 4e6676 356987 335970 b38e52 ffdda1 454b4b 2f4858 204961 1e3d4e 1f323c 172329".split(),
    48: "a6a79b 6299b1 5f8091 636664 18222e 46657a 336681 2f576f b38e52 ffdda1 42494c 2d4859 20455a 25343c 143345 122029".split(),
    49: "a09e90 967b69 4c86a1 45728b 18222e 63605f 415f72 30617a b38e52 ffdda1 2b546a 454546 2d4453 1d4256 1f323e 161f23".split(),
    50: "a6afad 7b919d 778089 4f7e99 18222e 626c74 4a697d 38637c b38e52 ffdda1 3f4d55 304c5f 244960 283a44 19394d 162731".split(),
    51: "89a5a9 648795 468aa4 417c95 18222e 4f6f7c 386e86 2d6881 b38e52 ffdda1 345665 27556b 1d5166 214251 134155 14313e".split(),
    52: "b7b5b0 7a9eb5 748997 5382a0 18222e 5d6d77 466b84 34627f b38e52 ffdda1 3b4d59 2a4b61 1e4660 263339 1b2b36 13242f".split(),
    63: "dabdd4 c0a4ca b996c5 9b94c1 18222e a182cc 9f8197 817dab b38e52 ffdda1 876c94 6b6a94 6d5881 52567b 4a486c 35334d".split(),
    64: "eacbd8 cfaac6 c297b1 ac8fc2 18222e ad7f9b 9b7bac 8972a7 b38e52 ffdda1 86668d 73649a 72567e 5b5387 524876 3c3557".split(),
    66: "fbe5e4 f2cbdb e7b7d3 d3abc9 18222e c89bbc be8cb4 a582ad b38e52 ffdda1 9672a0 8d6495 6f5a8f 614378 4e3a6d 382e57".split(),
    68: "edcbc7 d7b4bf cca5bb b5a0c0 18222e b592b4 a68fba 9789bb b38e52 ffdda1 987da9 8a79a5 7e7aaf 7a719b 70668d 555272".split(),
    69: "e5c6de c6a2d2 b890bf a68ac0 18222e 9c7bc6 9c788e 856fa5 b38e52 ffdda1 7c618e 74577b 604d75 553f5f 443859 332541".split(),
    70: "e9d2e2 d2b9d9 c7accf b9a5d2 18222e b29bc3 ac8fb5 9a8abb b38e52 ffdda1 927ba7 8b6e92 726899 6c5475 564d75 43364e".split(),
    71: "f0cfcb dcb4c0 c8a1be b28ecb 18222e b48b9a 9b7faf 8d70a8 b38e52 ffdda1 8d6c80 7364aa 78617f 6e5273 5a4d80 3f2d46".split(),
    72: "ebd3e6 d0b2d1 c3a0c8 b299c3 18222e aa8fbd a285b2 927eab b38e52 ffdda1 87729e 7f6a8f 70618b 66557d 5b507d 493c5b".split(),
    100: "1a1813 27241b 332d24 41392d 4d5751 4f4538 546c69 5b868c 674e3b 6a817b 779798 785f49 81a3a5 8f745c 8fabaa b1baae".split(),
    101: "231a18 2f323d 322422 383f51 402c25 474f65 4c3a39 4f4d5c 555b73 624742 67697f 6c565a 86615b 8c7479 a48686 c7a596".split(),
    102: "241916 35241f 422d28 463a40 554449 563427 673d2d 675153 7c4934 806366 995b3e a0766f bc6942 d17d5b ea8c5b f9af6e".split(),
    # NER optics and indicator lights occupy very few pixels. Reserve accent inks per scene.
    103: "19151a 271f26 1f515b 40314c 433234 523c65 5b3f3e 624b77 6c5761 51cdcf 816a87 937793 a988a2 bf97ac d3a4b3 ffd8af".split(),
    104: "201b22 3c9baf 393048 453c5e 53476f 564984 63518d 725a99 8663a7 9b6cbd ffc367 b580b3 b679cb d18dca eaa1d2 fac7dc".split(),
    105: "1f1d25 2c2937 363245 3f3b51 494361 534c72 467e96 625b7e 756c98 7767aa 887ab3 9587c0 a190c7 b39bce caa5d1 f7d7ed".split(),
    106: "141317 238e9d 272329 322b33 363b4a 40505e 473634 4e6a79 604643 6c86a0 745f67 72e0eb 875642 ffbf74 8f7b72 c5aeaa".split(),
    107: "101016 1e1c27 2d293b 875446 403d5d 504e75 514f62 61627d 4dc0f2 717696 776fab 868aac 8c84c2 9f9ccc b0acd7 e5dafa".split(),
    108: "111014 246571 1f1e25 51c2d9 2f2a35 3b3340 40415a 4b3e47 4e516d 5f4d55 656280 7a7c95 805e5c fc9d50 a37262 cdb29f".split(),
    109: "0f0e13 1b1824 272235 342f4b 423d5b 177da0 515079 564a91 63659a 6f5bb4 727abf 818bd3 64dbff 9169ce a975e2 cd8ff2".split(),
    110: "1c1a1b 272426 332d30 463d50 4b4035 615473 655449 45b9b8 7e6755 8c7ba2 99809c eead56 ad93b3 bf968f d6abac f0cabd".split(),
    111: "17192c 22233d 2e2e50 363d74 3a4a87 7152a0 454b74 495b94 56bbde 585981 5b6db3 656ea2 727db9 868bc0 8ca2d0 ff9d39".split(),
    112: "05080b 482f69 14181e 1b222b 222c39 296675 29364e 30454f 314260 385363 3c5377 466789 557ea6 6495c2 6dc9eb a7def6".split(),
    113: "111118 1b1a25 272537 34314c 3d3a5f 49456f 816043 5b4f91 636c9d 7585b6 7663a5 35dafa 8f7abc 93c4e7 a98fd0 c0f7fd".split(),
    114: "151314 201b1d 2c2327 3c2e33 493850 5c494f 6c565b 866869 997477 499ba7 bd8471 d29588 e59769 f6a96f fdb96b fed87d".split(),
    115: "141518 218498 23272d 2f3239 3b535f 3d3e45 564a6a 584c4b 616074 6fc7d6 7b798b 9b716a 9b98a7 c88c73 cababe ffc27a".split(),
    116: "23222a 312d3d 3e3951 514962 53497d 61568e ecaa57 42cde4 74669e 7a62b0 8a79b5 9171c6 a488d1 b597dd c2b6e8 e6c2ff".split(),
    117: "0e0c09 191614 231e1d 2f2929 216772 41362c 454657 51433c 595b7a 675751 44d9e1 7d7372 755494 978c81 9caad5 ffc17d".split(),
    118: "1f1b22 302934 42384c 50466f 5a4f7f 66598e 5d719e 806ca3 60cef2 847bb1 908dbd 9b74a1 b983a3 ce8fa2 e89c90 fbb98c".split(),
    120: "fec58a fcac6f f6c58d b6bd96 fcaa6c e6994c c28e59 708b78 a67240 a45c28 715b45 64462f 444a47 3e393a 312e2f 131f2d".split(),
    121: "dc9f43 c67118 6f7d75 67635d a7531b 62544c 215377 0c4d7a 883f1b 553929 363c45 2d2627 0c4773 084471 0e3558 0f1c28".split(),
    122: "edbf62 c38033 d56517 96622e f15003 ac4d14 7d4b22 554536 6e3617 4a3528 372f2a 271e1b 102334 0a1726 0a1624 08121f".split(),
    123: "fdd073 fd8945 f18f48 aa8650 f86835 f66031 dd6633 8c6742 f45e30 f4591c a85020 774c2b 564634 374b4d 362920 141c22".split(),
    124: "c1cd97 a78b4a cb6c21 3e685c e14d0d 8c4f25 30504d 124b52 963416 3d2e27 133c45 162832 0e3641 0e343f 0a1e2d 041529".split(),
    125: "c5bf96 a39c73 c6843b 6c836f ef6b0f a36e2e 736c50 396a63 ca550d 7f4e1f 58553e 533c22 285652 224541 25312b 151d1c".split(),
    126: "f9e08f dcb253 69b08e 48877c 507566 197487 147187 136c82 d15916 694d36 1f505e 126980 11687f 11647a 0f677f 0b5871".split(),
    127: "fee695 fddf7d fddd7d ebd394 d4ae7a ca8d57 7daa95 868e74 dd6f2a 976e4c c4571c 8a5231 5d5b51 543f34 432d27 151e2c".split(),
    128: "f0d8ae d7ba8b aeaf98 7fa198 af8d63 7e9187 749991 709089 c86e32 bb5721 7d705d 7c4f30 5f6c68 585147 4d3b2f 2b2c2c".split(),
    129: "ccdcab 1bdfd5 c4894b 568474 d3541c a5572a 74583f 43524c 8a3c1c 4a392e 2c393c 282425 102936 0d2130 0e1e29 0a1621".split(),
    130: "febd7b fcb071 fcaf70 fcae6f ebb97e dda56c bc9b74 80927c b57739 727c6c a15129 6d4a30 557770 473b31 332c29 1b2228".split(),
    131: "fbc861 f4a418 edb247 abb285 efa11c c98939 858b67 5f8a75 d66517 b95012 6d6140 694121 3c4d47 293839 332922 17242c".split(),
    132: "f7c66a ee9937 c39551 808868 eb631c 9c6332 6a5d47 405352 5f3c28 2d3335 134248 172d37 114047 0e3f48 0b2434 04192c".split(),
    133: "fcdb95 f5c578 dcb780 b0af92 cd8946 a8845b 817d6e 377a89 cc5720 815633 4c5049 322d29 0b6582 076381 06617e 0a3d50".split(),
    134: "fdde7d f8d36f e5c66f d2b16a a1b383 909f70 5b9f83 488c77 b16524 5a6241 28796e 225c53 0e6864 0b5f5e 0a5d5c 095858".split(),
    135: "f4d8a3 d9a66a d28746 a08159 cb6125 a06536 7c5f3f 4a5d56 b44714 754123 464136 452d1f 20353d 172834 162732 171f26".split(),
    136: "f0e6c8 ebb65f bdbdb6 66a8c9 c17f2e 7c786e 2787bf 19729e b34c0b 734a25 48443c 3b2719 06578c 03457b 0c3252 0b151e".split(),
    137: "efa43c a48644 b56920 72633c 9b4a14 694925 50422d 2d3e38 4e2c16 312922 232a2a 1f1d1d 0f262c 0e1c24 0c161e 06101a".split(),
    138: "fedbaa fdd5a3 fdca9c fdbe92 fdb589 fcab80 f1c193 a6b49a be9166 b16c42 739b8f 727767 ab512c 714b36 514139 342a28".split(),
    139: "f9cf96 ccb391 e18f57 9c8a73 ee6a30 ab6d43 82694f 60655d d74d2a c93827 765237 7a422c 4f493e 354745 3e362c 232e2d".split(),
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
    elif faction == 4:  # Hive hexagonal bio-ring
        shape(9, (6,1),(10,3),(10,7),(6,10),(2,7),(2,3))
        shape(4, (6,3),(8,4),(8,6),(6,8),(4,6),(4,4))
        oval(image, 9, 79, 5, 1, 1)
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
    fallback = tuple(round(v * 1000 / 255) for v in bytes.fromhex(POSTER_INKS[4]))
    lines.append(f"posterInk other = {fallback}.")
    for card in POSTERS:
        lines.append(f"hasPoster {card} = True.")
    lines.append("hasPoster other = False.")
    for card, colors in CARD_INKS.items():
        for index, color in enumerate(colors):
            rgb = tuple(round(v * 1000 / 255) for v in bytes.fromhex(color))
            lines.append(f"cardInk {card} {index} = {rgb}.")
    lines.append("cardInk id index = posterInk index.")
    subjects = {faction * 20 + index: subject
                for faction, names in enumerate(SUBJECTS)
                for index, subject in enumerate(names.split())}
    for card in sorted(subjects.keys() | POSTERS.keys()):
        image = illustration(meshes, subjects.get(card), card)
        if card < 100:  # Neutral mobs are unbadged. NER insignia are painted into the art.
            press_mark(image, card // 20)
        data = encode(image)
        chunks = [data[i:i+160].replace("\\","\\\\") for i in range(0,len(data),160)]
        lines.append(f"plate {card} = " + '\n  + '.join('"'+s+'"' for s in chunks) + ".")
    (ROOT/"src/cardplates.fpr").write_text("\n".join(lines)+'\nplate id = "".\n')


if __name__ == "__main__":
    main()
