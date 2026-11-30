"""Run the matched-seed evaluator experiment on macOS with sibling fprisc and qos."""
import argparse
import contextlib
import hashlib
import json
import math
import os
from pathlib import Path
import random
import selectors
import shutil
import statistics
import struct
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[1]
FPR = GAME.parent / 'fprisc'
BATCHES = (1, 16, 128, 1024)
CHAMPION = json.loads((HERE.parent / 'target-v1/champion.json').read_text())['weights']


def build_simulator(work, env, programs):
    shutil.copytree(GAME / 'src', work, dirs_exist_ok=True)
    shutil.copytree(GAME.parent / 'qos/programs/mods', work / 'mods')
    with (work / 'mods/sfx.fpr').open('a') as f:
        f.write('\nsndPlay tone = error "unexpected hosted playback".\n')
    for path in [*HERE.parent.glob('*.fpr'), HERE / 'probe.fpr']:
        shutil.copy(path, work)
    for name in programs:
        subprocess.run([FPR / 'fpr', 'build', work / (name+'.fpr'), '--harts', '4',
                        '-o', work / name], env=env, check=True)


def build(work, env):
    build_simulator(work, env, ('probe', 'trainer'))
    subprocess.run(['clang', '-O2', '-fobjc-arc', '-framework', 'Foundation',
                    '-framework', 'Metal', HERE / 'metal.m', '-o', work / 'score'], check=True)


@contextlib.contextmanager
def service(work, weights, backend):
    command = [work / 'score', 'cpu' if backend == 'cpu' else HERE / 'score.metal']
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as p:
        try:
            p.stdin.write(struct.pack('<545f', *weights))
            p.stdin.flush()
            if p.stdout.read(1) != b'R':
                raise RuntimeError(f'{backend} service failed to start')

            def score(rows):
                flat = [v for row in rows for v in row]
                p.stdin.write(struct.pack(f'<I{len(flat)}f', len(rows), *flat))
                p.stdin.flush()
                return struct.unpack(f'<{len(rows)}f', p.stdout.read(4 * len(rows)))
            yield score
        finally:
            p.stdin.close()
            if p.wait():
                raise RuntimeError(f'{backend} service exited {p.returncode}')


def play(work, env, score, seed, pairs):
    # Each process has at most one outstanding decision. Coalesce ready workers
    # without making fast matches wait for a slower seat to reach its next attack.
    records, ends = {}, {}
    latency = []
    start = time.perf_counter()
    with contextlib.ExitStack() as stack, selectors.DefaultSelector() as pool:
        for i in range(4):
            first = 2 * seed + i * (2 * pairs) // 4
            count = 2 * seed + (i+1) * (2 * pairs) // 4 - first
            p = stack.enter_context(subprocess.Popen([work/'probe', str(first), str(count)],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0, env=env))
            stack.callback(p.kill)
            # Buffered readline can prefetch the next decision after an end line,
            # so use a separate raw buffer per fd.
            pool.register(p.stdout, selectors.EVENT_READ, (p, bytearray(), first))
        while pool.get_map():
            pending, batch = [], []
            events = pool.select(timeout=60)
            if not events:
                raise TimeoutError("no simulator made progress in 60 seconds")
            for key, _ in events:
                p, buf, job = key.data
                chunk = os.read(key.fd, 65536)
                if not chunk:
                    if buf or p.wait():
                        raise RuntimeError('incomplete match stream')
                    pool.unregister(key.fileobj)
                    continue
                buf.extend(chunk)
                while b'\n' in buf:
                    line, _, tail = buf.partition(b'\n')
                    buf[:] = tail
                    if line.startswith(b'end '):
                        _, j, outcome = line.split()
                        if int(j) != job:
                            raise RuntimeError('unexpected match order')
                        ends[job] = int(outcome)
                        job += 1
                        pool.modify(key.fileobj, selectors.EVENT_READ, (p,buf,job))
                        continue
                    group = json.loads(line)
                    if not group or any(len(row) != 32 for row in group):
                        raise ValueError('malformed feature row')
                    records.setdefault(job, []).append(group)
                    pending.append((p,len(batch),len(group)))
                    batch.extend([[x / 16 for x in row] for row in group])
            if batch:
                before = time.perf_counter_ns()
                scores = score(batch)
                latency.append((time.perf_counter_ns() - before)/1000)
                for p, offset, length in pending:
                    best = max(range(length), key=lambda i: scores[offset+i])
                    p.stdin.write(f'{best}\n'.encode())
    elapsed = time.perf_counter() - start
    if set(ends) != set(range(2*seed,2*(seed+pairs))):
        raise RuntimeError('missing matches')
    decisions = [g for j in sorted(records) for g in records[j]]
    return decisions, ends, dict(matches_s=len(ends)/elapsed, seconds=elapsed,
                                  dispatches=len(latency), median_dispatch_us=statistics.median(latency))


def sol_scores(work, env, rows, repeats, inner=1, first_width=16):
    (work/'rows').write_text('\n'.join(' '.join(map(str,row)) for row in rows))
    lines = subprocess.check_output([FPR/'fpr','sol', HERE/'reference.sol',work/'model',
                    work/'rows',str(repeats),str(inner),str(first_width)], env=env, text=True).splitlines()
    scores = list(map(float, json.loads(next(line for line in lines if line.startswith('[')))))
    times = [int(line[3:]) for line in lines if line.startswith('ms ')]
    if len(scores) != len(rows) or len(times) != repeats:
        raise RuntimeError('incomplete Sol reference')
    return scores, times


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=72000)
    parser.add_argument('--pairs', type=int, default=16)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--throughput-pairs', type=int, default=128)
    parser.add_argument('--trace', type=Path, help='save recorded candidate groups as JSON')
    args = parser.parse_args()
    if min(args.pairs,args.throughput_pairs) < 2 or args.seed < 0:
        parser.error('need at least two pairs and a nonnegative seed')
    rng = random.Random(545)
    # Quantize once to the serialized model precision before either evaluator sees it.
    ws = struct.unpack('<545f', struct.pack('<545f', *(rng.uniform(-0.25,0.25) for _ in range(545))))
    result = dict(schema='terra-target-features-v1', model_seed=545, seed=args.seed,
                  pairs=args.pairs, batches={})
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        env = dict(os.environ, FPR_HOME=str(FPR), XDG_CACHE_HOME=tmp+'/cache',
                   SOL_CACHE_DIR=tmp+'/sol', XDG_STATE_HOME=tmp+'/state',
                   SOL_GPU='0', SOL_TABLE='0', SOL_JIT='0', FPR_HARTS='4')
        build(work, env)
        (work/'model').write_text('\n'.join(' '.join(map(str,row)) for row in
            [*(ws[i:i+33] for i in range(0,528,33)),ws[528:]]))
        cmd = [work/'trainer','eval','parallel',str(args.seed),str(args.throughput_pairs),*map(str,CHAMPION)]

        def champion():
            before = time.perf_counter()
            result['champion_outcomes'] = subprocess.check_output(cmd,env=env,text=True).strip()
            return 2*args.throughput_pairs / (time.perf_counter()-before)

        with service(work,ws,'cpu') as cpu, service(work,ws,'metal') as metal:
            groups, ends, result['cpu_trace'] = play(work, env, cpu, args.seed, args.pairs)
            gpu_groups, gpu_ends, result['metal_trace'] = play(work, env, metal, args.seed, args.pairs)
            result['identical_trajectories'] = groups == gpu_groups and ends == gpu_ends
            if args.trace:
                args.trace.write_text(json.dumps(groups)+'\n')
            champion()  # warm binary and filesystem caches
            runners = {'champion': champion}
            for name, backend in [('cpu',cpu),('metal',metal)]:
                def run(backend=backend):
                    _, outcomes, stats = play(work,env,backend,args.seed,args.throughput_pairs)
                    return stats['matches_s']
                runners[name] = run
            rates = {name: [] for name in runners}
            names = list(runners)
            for i in range(6):
                for name in names[i%3:]+names[:i%3]:
                    rates[name].append(runners[name]())
            result['throughput_matches_per_run'] = 2 * args.throughput_pairs
            result['matches_s_runs'] = rates
            result['matches_s_median'] = {name: statistics.median(xs) for name,xs in rates.items()}
            # Time one complete targeting decision, drawn from the measured corpus.
            # Includes packing, IPC, synchronization, output and first-best selection.
            for name, backend in [('cpu',cpu),('metal',metal)]:
                samples = []
                for group in groups:
                    rows = [[x/16 for x in row] for row in group]
                    before = time.perf_counter_ns()
                    scores = backend(rows)
                    max(range(len(rows)), key=scores.__getitem__)
                    samples.append((time.perf_counter_ns()-before)/1000)
                result[name+'_decision_us'] = statistics.median(samples)
            flat = [[x/16 for x in row] for g in groups for row in g]
            result.update(decisions=len(groups), candidates=len(flat),
                          trace_sha256=hashlib.sha256(json.dumps(groups).encode()).hexdigest())
            # Cover entire trace, including groups spanning a chunk boundary.
            reference, gpu = [], []
            for i in range(0,len(flat),1024):
                chunk = flat[i:i+1024]
                reference.extend(sol_scores(work,env,chunk,1)[0])
                gpu.extend(metal(chunk))
            offset = disagreements = choices = 0
            for group in groups:
                legal = range(offset,offset+len(group))
                choices += len(group)>1
                disagreements += max(legal,key=reference.__getitem__) != max(legal,key=gpu.__getitem__)
                offset += len(group)
            result.update(multichoice=choices, move_disagreements=disagreements)
            for n in BATCHES:
                rows = [flat[i % len(flat)] for i in range(n)]
                repeats = 7
                inner = max(1, 64 // n)
                expected, times = sol_scores(work,env,rows,repeats,inner)
                actual = metal(rows)
                samples = []
                for _ in range(50):
                    before = time.perf_counter_ns()
                    metal(rows)
                    samples.append((time.perf_counter_ns()-before)/1000)
                result['batches'][n] = dict(sol_median_ms=statistics.median(times[1:])/inner,
                    metal_roundtrip_us=statistics.median(samples),
                    max_error=max(abs(x-y) for x,y in zip(expected,actual)))
            if not all(math.isfinite(x) for x in reference+gpu):
                raise ValueError('nonfinite score')
            result['max_error'] = max(abs(x-y) for x,y in zip(reference,gpu))
    args.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    if (not result['identical_trajectories'] or disagreements or result['max_error'] > 1e-5
            or any(b['max_error'] > 1e-5 for b in result['batches'].values())):
        raise SystemExit('backend parity failed')


if __name__ == '__main__':
    main()
