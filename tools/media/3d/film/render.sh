#!/bin/bash
cd /home/claude/work/render/z6; P=/home/claude/work/bl/venv/bin/python
while pgrep -f "one.py pass main" > /dev/null; do sleep 2; done
echo "START $(date +%T)"
$P one.py guest guest 40 2>&1 | grep --line-buffered -E "Error:|Traceback|done"
$P one.py fly fly 20 54 all 2>&1 | grep --line-buffered -E "Error:|Traceback|done"
for k in bare full panels; do $P one.py still still 36 $k 1600 2>&1 | grep --line-buffered -E "Error:|Traceback|done"; done
echo "ALLDONE $(date +%T)"
