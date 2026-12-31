# draw.sh OUT JOBS : all pictures, every worker keeping to one scene at a time
o=$1; j=$2; python3 - <<'P' | xargs -P$j -L1 python3 scenes.py $o >/dev/null
for a,b in ((0,65),(65,130),(130,208),(208,297),(297,398),(398,454),(454,535),(535,688)):
    print(a,b)
P
