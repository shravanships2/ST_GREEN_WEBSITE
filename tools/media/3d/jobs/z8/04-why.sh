P="nice -n 10 /home/claude/work/bl/venv/bin/python why8.py"; O=/home/claude/work/render/z8/why
DUST=0.80 $P wash 800 1000 60 $O/wash.png
EXPO=0.45 $P units 800 1000 64 $O/units.png
CH=2750 TGZ=1780 DIST=6900 LENS=35 OX=4.3 OY=2.2 CS=0.72 CAZ=36 LP=2.2 LAZ=-70 EXPO=0.2 $P storm 800 1000 60 $O/storm.png
SKY=1.1 EXPO=0.92 CH=9000 TGZ=900 $P home 800 1000 56 $O/home.png
