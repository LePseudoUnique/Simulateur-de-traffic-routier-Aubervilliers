import json,glob,sys
b0=int((17.25-15.5)*12);b1=int((18.75-15.5)*12)
for c in sys.argv[1:]:
  R=[json.load(open(f'sumo/{c}_{g}.json'))['rues'] for g in (1,2,3)]
  o=[]
  for i,n in(('944','FelixF->NO'),('1473','FelixF->SE'),('1903','PontStains'),('1704','VHugo S'),('3084','SadiC')):
    s=[sum(r[i]['sorties'][b0:b1])/(b1-b0) for r in R];d=[x for r in R for x in r[i]['duree'][b0:b1] if x];o.append(f"{n} {sum(s)/3:.0f}v/h {sum(d)/max(1,len(d)):.0f}s")
  print(c,' | '.join(o))
