#!/bin/bash
for g in 1 2 3; do
for v in vert6 cycle120 sadi150; do echo soir $g zone_$v.json _$v sumo; done
for v in aval75 aval50; do echo soir $g zone_$v.json _$v sumo_$v; done; done | xargs -P4 -L1 python3 sumo_zone.py simuler > tests.log 2>&1
