"""python3 patch_ecoles.py <dossier sources/page> : pose la fiche par école. À lancer après patch104.py. Chaque texte doit exister une seule fois, sinon rien n'est écrit."""
import sys,os,shutil
P=sys.argv[1]; F={}; H=os.path.dirname(os.path.abspath(__file__))
def rep(f,o,n):
    s=F.get(f) or open(os.path.join(P,f),encoding='utf8').read()
    if s.count(o)!=1: sys.exit(f'{f} : {s.count(o)} fois : {o[:80]}')
    F[f]=s.replace(o,n)
rep('calques.js',"  ['shop', 'Commerces'],\n","  ['shop', 'Commerces'],\n  ['ecole', 'Écoles'],\n")
rep('legende.js',"  if (on('shop'))\n","  if (on('ecole')) AJ.ecole = ecolesLeg();\n  if (on('shop'))\n")
rep('couches.js',"  etatDraw(mk, dat);\n","  ecolesDessin();\n  ecoleCarte();\n  etatDraw(mk, dat);\n")
rep('fiche.js',"  S.sel = i;\n  tip.remove();","  S.sel = i;\n  EC.sel = EC.retour = null;\n  tip.remove();")
rep('fiche.js',"  S.sel = null;\n  fiche(false);\n  pick();\n}","  S.sel = null;\n  const ec = EC.sel != null;\n  EC.sel = EC.retour = null;\n  fiche(false);\n  pick();\n  if (ec) draw();\n}")
rep('fiche.js',"`<button class=\"x\" aria-label=\"Fermer\">×</button><h2>${esc(named","`<button class=\"x\" aria-label=\"Fermer\">×</button>${EC.retour != null ? `<button class=\"lk ecr\" data-ecret>‹ ${esc(D.ecoles.liste[EC.retour].nom)}</button>` : ''}<h2>${esc(named")
rep('reponse.js',"""${com ? '<button class="lk" id="b_com">Commerces</button>' : ''}</span>""","""${com ? '<button class="lk" id="b_com">Commerces</button>' : ''} <button class="lk" id="b_eco">Écoles</button></span>""")
rep('reponse.js',"  if (e.target.id === 'b_com') show('com');","  if (e.target.id === 'b_com') show('com');\n  if (e.target.id === 'b_eco') ecolesVoir();")
s=open(os.path.join(P,'style.css'),encoding='utf8').read().rstrip('\n')
F['style.css']=s+"""

/* fiche par école */
#leg .ecs { display: grid; grid-template-columns: 1fr; gap: 3px; font-size: 14.5px; font-weight: 600; margin: 2px 0 8px; }
#leg .ecs select { width: 100%; padding: 8px 8px 7px; border: 1.5px solid var(--mute); border-radius: 6px; background: var(--paper); color: var(--ink); font: inherit; font-weight: 400; font-size: 15px; }
#card .ecm { margin: 6px 0 0; font-size: 14.5px; line-height: 1.35; }
#card .ecm .lk { display: inline; font-size: inherit; text-align: start; }
#card .ecn b { font-size: 24px; }
#card .nota { color: var(--mute); font-size: 14px; margin: 0 0 8px; }
#card .ecl { margin: 4px 0 0; padding-inline-start: 18px; font-size: 15px; line-height: 1.4; }
#card .eca { list-style: none; margin: 0; padding: 0; }
#card .eca li { border-top: 1px solid var(--line); }
#card .eca .go { padding: 8px 0 6px; align-items: center; text-align: start; }
#card .eca small { display: block; color: var(--mute); font-size: 14px; line-height: 1.25; }
#card .ecv { flex: none; font-size: 14px; font-weight: 600; text-align: end; }
#card .ecv em { display: block; font-style: normal; font-weight: 400; color: var(--ink); }
#pane .eco ~ .sec .lk, #pane td .lk[data-ecf] { text-align: start; font-size: inherit; }
#card .ecr { display: block; margin: 0 40px 8px 0; font-size: 14.5px; text-align: start; }
"""
rep('detail.js',"  ['veg', 'Végétaliser', 'res',","  ['eco', 'Écoles', 'res', 'Le trafic devant chaque école, avant et après.'],\n  ['veg', 'Végétaliser', 'res',")
rep('detail.js',"  com: () => (B ? comPane()","  eco: () => ecoPane(),\n  com: () => (B ? comPane()")
o=open(os.path.join(P,'ordre.txt'),encoding='utf8').read(); assert 'ecoles.js' not in o and o.count('moi.js\n')==1
F['ordre.txt']=o.replace('moi.js\n','moi.js\necoles.js\n')
for f,t in F.items(): open(os.path.join(P,f),'w',encoding='utf8').write(t)
shutil.copy(os.path.join(H,'ecoles.js'),P); print('ok',sorted(F))
