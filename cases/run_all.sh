#!/bin/bash
# Through the Looking Glass · run every case on every model (needs the inference server: EPFL network or VPN).
#   bash cases/run_all.sh                                # the four models of the report on the three cases
#   CASES="DRIFT:drift" bash cases/run_all.sh            # one case only
#   bash cases/run_all.sh some/model-id                  # another chat model on every case
#   bash cases/run_all.sh some/model-id@base             # another base model (read as "Question: ... Answer: ...")
# Runs resume: only prompts that are new or were edited since the last run are scored.
# The server allows two parallel requests per key: run one terminal at a time.
cd "$(dirname "$0")"
if [ $# -eq 0 ]; then
  set -- xlr8harder/talkie-1930-13b-it-tf xlr8harder/talkie-1930-13b-base-tf xlr8harder/talkie-web-13b-base-tf zai-org/GLM-5.3-Flash
fi
for M in "$@"; do
  model="${M%@base}"; kind=""
  [ "$model" != "$M" ] && kind="--kind base"
  for C in ${CASES:-HEREDITY:heredity DRIFT:drift MONTECARLO:montecarlo}; do
    dir="${C%%:*}"; stem="${C##*:}"
    echo "=== $stem · $model"
    python3 run.py "$dir/${stem}_prompts.csv" --model "$model" $kind || echo "!!! $stem · $model stopped; run it again to resume"
  done
done
