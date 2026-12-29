"""Interface v69 : temps perdu dans les bouchons, « en journée » à la place de « heure creuse ». usage : ui69.py ui_v68.html sortie.html"""
import re,sys
s=open(sys.argv[1],encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
s,k=re.subn(r'(<title>Simulateur Aubervilliers, version )\d+',r'\g<1>69',s);assert k==1
r("offpeak:['en heure creuse','Heure creuse','Environ deux fois moins de voitures qu\\'en pointe.']","offpeak:['en journée','En journée, de 11 h à 15 h','Un peu moins de voitures qu\\'en pointe : les bouchons durent presque toute la journée.']")
r("p==='off'?'en heure creuse'","p==='off'?'en journée'")
r("moyenne ou en heure creuse.","moyenne ou en journée.")
r(" const kc=com();$('res')"," const pd=(x,i=3)=>Math.max(0,x.times[i]-x.timesVide[i]),bou=(a,b,z)=>`<br>Un trajet dure ${min(b)} au lieu de ${min(a)}, dont ${min(z)} de bouchons et d'attente.`;\n const kc=com();$('res')")
r("' Les autres trajets locaux dépassent la limite.':''),vhb)+mc","' Les autres trajets locaux dépassent la limite.':'')+bou(k.r.times[3],k.e.times[3],pd(k.e)),vhb)+mc")
r("'pour un trajet dans la ville','Durée moyenne en voiture')","'pour un trajet dans la ville','Durée moyenne en voiture, dont '+min(pd(k.r))+' perdues dans les bouchons')")
r("'<h2>Durée des trajets en voiture</h2>'","'<h2>Temps perdu dans les bouchons</h2><p>Durée du trajet moins durée du même trajet dans des rues vides, avec le délai normal des feux.</p>'+tb(th('Trajets',\"Aujourd'hui\",'Avec','Écart'),[['Habitants qui sortent',1],['Personnes qui entrent',2],['Trajets dans la ville',3]].map(([n,i])=>{const f=x=>Math.max(0,x.times[i]-x.timesVide[i]),a=f(r),b=f(e);return tr(n,sec(a),sec(b),(b-a<0?'−':'+')+sec(Math.abs(b-a)))}))+'<h2>Durée des trajets en voiture</h2>'")
r("D.plansV67?.[p]","D.autresPlans[p]")
r("Les plans à 74 et 26 filtres sont ceux de la version 67. ","Les plans à 74 et 26 filtres viennent des versions précédentes, recalculés avec les bouchons de cette version. ")
r("Le transit baisse moins, mais les trajets des habitants ne s'allongent pas.","Le transit baisse moins, mais les trajets des habitants ne s'allongent pas. 2 rues passent à double sens.")
r("const min=t=>Math.floor(t/60)+' min '+String(Math.round(t%60)).padStart(2,'0');","const min=t=>{t=Math.round(t);return Math.floor(t/60)+' min '+String(t%60).padStart(2,'0')};")
open(sys.argv[2],'w',encoding='utf8').write(s)
