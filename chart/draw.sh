# draw.sh OUT JOBS : all pictures, every worker keeping to one scene at a time
o=$1; j=$2; python3 - <<'P' | xargs -P$j -L1 python3 scenes.py $o >/dev/null
import re; beat = lambda n: .21 + .3725 * n
s = open('scenes.py').read(); CUT = eval(re.search(r'^CUT = ([^#\n]*)', s, re.M).group(1)); N = int(re.search(r'FPS, N = 30, (\d+)', s).group(1)); import math
c = [math.ceil(t * 30 - 1e-6) for t in CUT] + [N]
for a, b in zip(c, c[1:]): print(a, (a + b) // 2 + 1); print((a + b) // 2 + 1, b)
P
