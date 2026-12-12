"""Create a standalone playtest copy. F2 to F5 switch layouts during play."""
from pathlib import Path
import shutil,sys

here=Path(__file__).resolve().parent
root=here.parents[1]
dest=Path(sys.argv[1]).resolve()
if dest.is_relative_to(root):
    sys.exit("Use a new scratch directory outside the game.")
dest.mkdir(parents=True)
for folder in ('src','models','native'):
    shutil.copytree(root/folder,dest/folder)
for file in ('qos.toml','project.sol'):
    shutil.copy(root/file,dest)

def patch(name,original,replacement):
    path=dest/'src'/(name+'.fpr')
    text=path.read_text()
    if text.count(original)!=1:
        sys.exit('Check source in '+name+' for '+original)
    path.write_text(text.replace(original,replacement))

patch('model','snap = 0, auto','hudStudy = 0, snap = 0, auto')
patch('input','key m k | k == K.keyQ', '''key m k | k >= 60 and k <= 63 = ({ m | hudStudy=k - 60 }, Nil).
key m k | k == K.keyQ''')
patch('input','snap = m.snap,','hudStudy = m.hudStudy, snap = m.snap,')
patch('ui', 'uiTree slots m | m.prof.leftHud = leftSide slots m.', '''uiTree slots m | m.hudStudy == 0 =
  Box [Col, W uiW, H uiH] [topBar m, msgLine m, middle slots m, handBar slots m].
uiTree slots m | m.hudStudy == 2 = onSite slots m.
uiTree slots m | m.hudStudy == 3 = leftSide slots m.''')
with (dest/'src/ui.fpr').open('a') as output:
    output.write('\n'+(here/'layouts.fpr.in').read_text())
patch('scene','Rotation = use "rotation".','Bal = use "balance".\nRotation = use "rotation".')
patch('scene','cameraOf m | m.shake == 0 = camera.', '''cameraOf m | m.hudStudy == 2 =
  dx = ((m.ms * 7919) % 400 - 200) * m.shake / 300;
  dy = ((m.ms * 104729) % 300 - 150) * m.shake / 300;
  ((dx, 14400 + dy, 19100), (dx, 0, 5450), 1000).
cameraOf m | m.shake == 0 = camera.''')
patch('scene','  hqWreckage emblem stage x z d height (m.ms + s * 641).','''  damaged = hqWreckage emblem stage x z d height (m.ms + s * 641);
  if m.hudStudy == 2 then
    tint = if s == 0 then (755,950,1000) else (1000,891,800);
    size = if s == 0 then 64 else 96;
    above = if s == 0 then 3600 else 4050;
    anchor = z + (if s == 0 then 970 else 650);
    label = "HP {p.hq}    SUPPLY {p.stock}";
    w = textW label (size * 9);
    filled = Int.max 0 (Int.min w (w * p.hq / Bal.hqFor m.extended));
    accent = if s == 0 then (350,825,1000) else (1000,360,240);
    track = Ent "cube" (x,above + size * 2,anchor) 0 (w + 60,size * 2,32) (18,27,40,935) :: damaged;
    line = if filled == 0 then track else
      Ent "cube" (x - (w - filled) / 2,above + size * 2,anchor + 20) 0 (filled,size,32) accent :: track;
    shadow = txtC line label (x + size / 2) (above - size) (anchor - 12) size (10,15,23);
    txtC shadow label x above anchor size tint
  else if s == 1 and m.hudStudy == 0
    then txtC damaged "HQ {p.hq}" x 3400 (z + 750) 95 Pl.white
    else damaged.''')
