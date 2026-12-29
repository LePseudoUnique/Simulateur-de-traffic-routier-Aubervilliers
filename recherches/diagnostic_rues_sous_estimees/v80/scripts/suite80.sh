while pgrep -f file80.sh >/dev/null; do sleep 5; done
L=landy,cibles,quai
(for a in "d0 lcq:$L:5 lcq:$L:9" "d1 lcq:$L:6" "d2 lcq:$L:7" "d3 lcq:$L:8"; do bash file80.sh $a & done; wait)
