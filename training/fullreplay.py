"""Replay stored actor choices against the recorded opponent, verifying each public state."""
import argparse
import json
import os
from pathlib import Path
import tempfile
from neural import bench
from fullimitation import run


def main(argv):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('replay',type=Path)
    args=parser.parse_args(argv)
    saved=json.loads(args.replay.read_text())
    expected=saved['outcomes']
    if len(expected)%4 or not expected or saved['opponent']!='terra-full-policy-v1':
        parser.error('unsupported replay schedule')
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        env=dict(os.environ,FPR_HOME=str(bench.FPR),XDG_CACHE_HOME=tmp+'/cache')
        bench.build_simulator(work,env,['decisionprobe'])
        _,results,seen=run(work,env,'replay',saved['seed'],len(expected)//4,saved['genome'],
                           replay=saved['decisions'])
        if results!=expected or seen!=saved['decisions']:
            raise RuntimeError('replay mismatch')
        print(f'Verified {len(results)} matches and {len(seen)} decisions.')
