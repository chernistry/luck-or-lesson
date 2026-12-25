#!/bin/zsh -l
# Looks once a minute how busy the computer is and starts the part through the owner's plans when the load of the last five minutes has been below 20 three times
# in a row, with three requests at once for each company. Gives up after twelve hours, or as soon as a file named luck-stop lies in this folder.
cd "$(dirname "$0")" || exit 1  # always the same folder
calm=0
for minute in {1..720}; do
  [[ -e luck-stop ]] && { date -u "+stopped by luck-stop %H:%M:%S" >> luck-when-quiet.log; exit 0; }
  load=$(sysctl -n vm.loadavg | awk '{print int($3)}')
  if (( load < 20 )); then (( calm += 1 )); else calm=0; fi
  if (( calm >= 3 )); then
    date -u "+started %H:%M:%S, load $load" >> luck-when-quiet.log
    exec ./luck-plans.sh 3
  fi
  sleep 60
done
date -u "+never quiet, gave up %H:%M:%S" >> luck-when-quiet.log
