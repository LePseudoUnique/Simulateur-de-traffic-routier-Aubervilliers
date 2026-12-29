# file80.sh dossier job... ; job = nom:options:tirage
D=$1; shift; cd /root/w
for j in "$@"; do IFS=: read n o t <<< "$j"; TIR=$t-$t CO=1 python3 tirer80.py /root/w/$D ${n}_$t $o 1 > log80_${n}_$t.log 2>&1; done
