#!/bin/zsh -l
# The part of the counted run through the owner's plans, one run of each company at a time: luck-plans.sh [requests at once, 5]. It loads the computer: look at
# `uptime` first. What is there is not asked for again, so the same command goes on after a break. To stop it: touch luck-stop in this folder.
# The two older GPT models come last, and only if every chain of the others is through; if only refused files are missing there, start them by hand.
cd "$(dirname "$0")" || exit 1  # always the same folder
[[ -e luck-stop ]] && { echo "a file named luck-stop lies here"; exit 1; }
many=${1:-5}
mkdir -p oddities/luck-claude oddities/luck-gpt oddities/luck-gpt-line
note() { echo "$(date -u +%H:%M:%S) $*" >> luck-plans.log; }
caffeinate -i -w $$ &
{ nice -n 10 uv run luck.py run luck-claude claude-haiku-4-5 claude-opus-4-5 claude-haiku-5-5 claude-sonnet-5-6 claude-opus-5-6 claude-fable-5-2 --at-once $many >> oddities/luck-claude/run.log 2>&1
  note "Claude ended with $?"; } &
claude=$!
{ nice -n 10 uv run luck.py run luck-gpt gpt-6-luna gpt-6.2-sol gpt-6.3-astra --at-once $many >> oddities/luck-gpt/run.log 2>&1
  code=$?; note "GPT ended with $code"
  if (( code == 0 )) && [[ ! -e luck-stop ]]; then
    nice -n 10 uv run luck.py run luck-gpt-line gpt-5.6-sol gpt-6-sol --short --at-once $many >> oddities/luck-gpt-line/run.log 2>&1
    note "GPT, the two older ones, ended with $?"
  else
    note "GPT, the two older ones, not started"
  fi; } &
gpt=$!
wait $claude $gpt
note "all ended"
