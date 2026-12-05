"""Compare the main rules to the approved private build on its 40 held-out deals."""
import csv
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ecology_study import OUT, build, match

SEED = 3651000
FIELDS = ('winner','rounds','env','turns','deficits','deaths_near','deaths_far',
          'hq_damage','mob_hq_damage','spawns','eligible_spawns','leader_spawns',
          'plating','acid','spores','metabolism','first_evolutions','first_spawn')


def verify(exe, level):
    path = OUT/f'raid-bank-4-env-confirm-{SEED}-level-{level}.csv'
    with path.open() as stream:
        reference = list(csv.DictReader(stream))
    weights = json.loads((OUT/f'policy-level-{level}.json').read_text())['weights']
    deals = [tuple(int(r[k]) for k in ('near','far','seed_near','seed_far')) for r in reference]
    assert len(deals) == len(set(deals)) == 800
    with ThreadPoolExecutor(6) as pool:
        for old,new in zip(reference, pool.map(match, [(exe,level,weights,d,2,1,1) for d in deals]), strict=True):
            for k in FIELDS:
                after = '' if new[k] is None else str(new[k])
                assert old[k] == after, (level, old['seed_near'], old['seed_far'], k, old[k], after)
    return len(deals)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        exe=build(Path(work))
        report=dict(seed=SEED, compared_fields=FIELDS, identical_games={level:verify(exe,level) for level in (2,3)})
    (OUT/'adopted-rules-parity.json').write_text(json.dumps(report,indent=2)+'\n')
