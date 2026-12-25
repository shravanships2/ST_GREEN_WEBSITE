#!/bin/bash
# runs jobs/*.sh one after the other, in name order; new ones may be added while it runs; ends when a file named stop is there and nothing is left
cd /home/claude/work/render/z7
while true; do
  j=$(ls jobs/*.sh 2>/dev/null | head -1)
  if [ -n "$j" ]; then echo "START $j $(date +%T)"; bash "$j" 2>&1 | grep --line-buffered -E "^done|Traceback|Error" | cut -c1-200; mv "$j" done/; echo "END $j $(date +%T)"
  elif [ -f stop ]; then echo "ALLDONE $(date +%T)"; exit 0; else sleep 3; fi
done
