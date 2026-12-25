export HDRI=sunrise.exr WS=0.9 ROT=120 EXPO=-0.2 EMI=0.9 N=32 A=24
for s in 8 4 2 1; do nice -n 10 /home/claude/work/bl/venv/bin/python shield8.py 600 686 28 /home/claude/work/render/z8/shield 0 31 $s; done
