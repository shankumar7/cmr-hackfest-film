"""Shares the pictures between machines: parts.py PART PARTS [SHOT ...] prints 'SHOT FROM:TO' for one of them."""
import sys
from shots import SHOTS
COST = dict(table=5, arch=9, avenue=12, tower=9, medal=6, block=9, unroll=9, themes=9, push=10, numbers=8, air=10, old=5, rise=9, sign=9, gate=10, arrive=11, palms=12, launch=11, hall=9, stage=9, end=10); COST.update({'break': 5, 'themes2': 9, 'right': 8, 'low': 9})   # Seconds for a picture, in relation to each other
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
