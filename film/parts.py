"""Shares the pictures between machines: parts.py PART PARTS [SHOT ...] prints 'SHOT FROM:TO' for one of them."""
import sys
from shots import SHOTS
COST = dict(table=6, arch=8, avenue=9, tower=7, medal=6, block=12, unroll=11, themes=10, gate=10, numbers=10, arrive=10, air=7, vine=12, honour=12, group=14, rise=8, sign=9, palms=12, launch=13, themes2=11, convener=6, principal=6, hall=12, stage=12, end=9); COST['break'] = 6   # Seconds for a picture, in relation to each other
START = 25   # Building a set costs about this much
def share(part, parts, wanted=(), step=1):
    every = [(n, f) for n, (a, b, s) in SHOTS.items() if s and (not wanted or n in wanted) for f in range(0, b - a, step)]
    total, done, mine = sum(COST[n] for n, _ in every), 0, {}
    for n, f in every:
        if int(done * parts / total) == part: mine.setdefault(n, []).append(f)
        done += COST[n]
    return {n: (f[0], f[-1] + 1) for n, f in mine.items()}
if __name__ == '__main__':
    step = 1; a = sys.argv[1:]
    if a[-1].startswith('step='): step = int(a.pop()[5:])
    for n, (x, y) in share(int(a[0]), int(a[1]), a[2:], step).items(): print(n, f'{x}:{y}:{step}')
