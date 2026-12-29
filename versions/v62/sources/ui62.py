"""Applique les changements de la v62 à la page de la v61. Usage : ui62.py ui_v61.html ui.html"""
import sys
s=open(sys.argv[1],encoding='utf8').read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
r('version 61</title>','version 62</title>')
r("Texte du script de calcul de la v61.","Texte du script de calcul de la v62.")
r("['cmp','Comparer'],","['cmp','Comparer'],['ori','Origines'],")
r(" if(tab==='com')h="," if(tab==='ori')h=oriPane();\n if(tab==='com')h=")
r("function pane(){",r"""function oriPane(){const O=D.sim.origines,K=D.sim.communes,g={};O.communes.forEach(x=>{const c=K[x.c];if(c.code==='93001')return;const k=c.groupe==='Paris'?'Paris':c.nom,y=g[k]||(g[k]={k,p:0,a:0,f:'ko'});y.p+=x.part_transit;y.a+=x.entrant+x.sortant;if(x.fiab==='mid')y.f='mid'});
 const L=Object.values(g),row=x=>tr(esc(x.k),nf(x.p)+' %',nf(Math.round(x.a/100)*100)),a=L.slice().sort((x,y)=>(y.p*O.source.traversants_jour/100+y.a)-(x.p*O.source.traversants_jour/100+x.a)),n=20;
 return `<h2>D'où viennent les voitures</h2><p>Environ ${nf(Math.round(O.source.traversants_jour/1000)*1000)} voitures par jour entrent dans la ville et en ressortent sans s'y arrêter, à plus ou moins ${nf(Math.round(O.source.traversants_et/100)*100)} près selon le tirage. « De passage » donne la part de ces trajets qui part de la commune ou y arrive. Un trajet a deux bouts : le total dépasse 100 %.</p><p>« Avec la ville » compte les trajets par jour entre la commune et Aubervilliers, dans les deux sens.</p>`+tb(th('Commune','De passage','Avec la ville'),a.slice(0,n).map(row))+`<details><summary>Les autres communes</summary>${tb(th('Commune','De passage','Avec la ville'),a.slice(n,n+80).map(row))}</details><p>Ce sont des estimations, sans comptage commune par commune. ${esc(O.source.texte)}. Moyenne de ${O.source.tirages} tirages. Sous 2 %, l'ordre des communes n'est pas sûr.</p>`}
function pane(){""")
r("""<dt>Quartier</dt><dd>${esc(c.block_label)}</dd>""","""${(o=>o?`<dt>D'où viennent les voitures (estimation, ville aujourd'hui)</dt><dd>${o.top.map(t=>esc(D.sim.communes[t[0]].nom.replace(' Arrondissement',''))+' '+nf(t[1])+' %').join(', ')}</dd>`:'')(D.sim.origines_rues[D.cat.indexOf(c)])}<dt>Quartier</dt><dd>${esc(c.block_label)}</dd>""")
open(sys.argv[2],'w',encoding='utf8').write(s)
