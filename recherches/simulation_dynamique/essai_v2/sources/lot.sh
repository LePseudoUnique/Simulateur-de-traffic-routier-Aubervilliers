#!/bin/bash
# lot.sh "cas..." "graines..." [zone] [suffixe]
for g in $2; do for c in $1; do echo $c $g $3 $4; done; done | xargs -P4 -L1 python3 sumo_zone.py simuler >/dev/null
