"""Transforme la version précédente en v84. usage : appliquer.py <racine de la copie> <ancienne version>"""
import sys,shutil,os,re
R=sys.argv[1]+'/';A=sys.argv[2];F=os.path.dirname(os.path.abspath(__file__))+'/fichiers/'
def ed(f,*l):
    t=open(R+f,encoding='utf8').read()
    for a,b in l:
        assert t.count(a)==1,(f,t.count(a),a[:90]);t=t.replace(a,b)
    open(R+f,'w',encoding='utf8').write(t)
for f,g in [('cas.js','sources/cas.js'),('projet.py','sources/projet.py'),('projet.js','sources/page/projet.js'),('projet_republique_regles.json','calcul/projet_republique_regles.json'),('projet.sh','sources/projet.sh'),('test_projet.js','sources/tests/projet.js'),('test_chercher.js','sources/tests/chercher.js'),('controle_tirages.js','sources/controle_tirages.js'),('controle.js','sources/page/controle.js')]:
    if os.path.exists(F+f): shutil.copy(F+f,R+g)
# --- page
ed('sources/page/ordre.txt',('\nplan.js\n','\nplan.js\nprojet.js\n'))
ed('sources/page/etat.js',
("""  KT = x.tir;
  if (k !== 'rouverte' && S.rep) {
    S.rep = false;
    toast('Projet République retiré : il suppose la traversée rouverte.', false);
  }
}
/* le projet République n'a de sens que si la traversée rouvre */
function projet() {
  S.rep = !S.rep;
  if (S.rep && S.sit !== 'rouverte') {
    situation('rouverte');
    return true;
  }
  return false;
}
""","""  KT = x.tir;
}
/* v84 : le projet République se combine avec toutes les villes de départ. Ce qui le contredit est signalé (projet.js), jamais bloqué. */
function projet() {
  S.rep = !S.rep;
}
/* nom d'un cas publié : r = projet seul, r1 = projet et 12 sens uniques (sources/cas.js) */
const casProjet = () => 'r' + (S.sc ? cid() : '');
/* marge habituelle des plans publiés : les cas ajoutés avec le projet n'y entrent pas, pour ne pas changer les marges des autres résultats */
const pourMarge = (o, k = S.sit) => Object.entries(o).filter(([c]) => c[0] !== 'r' || (c === 'r' && k === 'rouverte')).map(x => x[1]);
"""),
("r: 'République seul' }","r: 'République seul', ...Object.fromEntries(VL.map(v => ['r' + v.id, 'République et ' + v.court])) }"))
ed('sources/page/calcul.js',
("self.onmessage = ({ data: m }) => {\n  try {\n    if (m.init) {","""/* v84 : ce que le projet République demande et que le réseau calculé ferme, avec la cause (projet.js) */
function horsProjet(E, m, rl) {
  const o = (sc, r) => E.etat(sc, r, true, true).openEval, c = o(m.sc, rl), a = o(0, []), b = o(m.sc, []), l = [];
  I0.regles.forEach((x, r) => {
    const q = {};
    x.brins.forEach(i => { if (!c[i]) { const p = !a[i] ? 'ville' : !b[i] ? 'plan' : 'rue'; (q[p] = q[p] || []).push(i); } });
    for (const par in q) l.push({ r, par, b: q[par] });
  });
  return l;
}
self.onmessage = ({ data: m }) => {
  try {
    if (m.init) {"""),
("ctl: rl.length ? controle(E, m, rl) : null });","ctl: rl.length ? controle(E, m, rl) : null, prj: m.rep ? horsProjet(E, m, rl) : null });"),
("rendus: D.plan.rendus, sit: S.sit, axes });","rendus: D.plan.rendus, sit: S.sit, axes, regles: D.projet.regles });"),
("  CTL = m.ctl;\n","  CTL = m.ctl;\n  PRJ = m.prj || null;\n"))
ed('sources/page/journee.js',("{ b: B, ctl: CTL }","{ b: B, ctl: CTL, prj: PRJ }"),
("mediane(Object.values(IN.pk).map(","mediane(pourMarge(IN.pk).map("),("    Object.values(x.cas).map(c => {","    pourMarge(x.cas).map(c => {"))
ed('sources/page/effets.js',("Object.values(IN[per()]).map(","pourMarge(IN[per()]).map("))
ed('sources/page/types.js',("Object.values(IN[per()]).map(","pourMarge(IN[per()]).map("))
ed('sources/page/climat.js',("Object.values(CT.sit).flatMap(x => Object.values(x))","Object.entries(CT.sit).flatMap(([k, x]) => pourMarge(x, k))"))
ed('sources/page/reponse.js',("    (S.rep && S.sc) ||\n",""),("[S.rep ? 'r' : cid()] || null","[S.rep ? casProjet() : cid()] || null"),
("const seul = SEUL() && !S.sc && !S.rules.length && !S.l15;","const seul = SEUL() && !S.sc && !S.rules.length && !S.l15 && !S.rep;"),
("    : s && m && S.sit === 'aujourdhui'","    : s && m && !S.rep && S.sit === 'aujourdhui'"))
ed('sources/page/bilan.js',("""  (NV && S.niv !== NV.actif) ||
  (S.rep && S.sc)
    ? null""","""  (NV && S.niv !== NV.actif)
    ? null"""),("    : S.rep\n      ? 'r'\n","    : S.rep\n      ? IN.pk[casProjet()]\n        ? casProjet()\n        : null\n"),
("...(S.sit === 'rouverte' ? ['r'] : [])]","...['r', 'r1'].filter(k => o[k])]"),
("pour chaque aménagement seul et pour le projet République seul,","pour chaque aménagement seul, et pour le projet République seul ou avec les 12 sens uniques,"))
ed('sources/page/phrase.js',
("Suppose la traversée rouverte, mais en sens unique : c'est ce que prévoit le Département pour 2027. ","Le Département prévoit de rouvrir la traversée en sens unique en 2027. Si un autre choix contredit le projet, une alerte le dit. "),
("    else if (projet()) toast('Le projet suppose la traversée rouverte : la situation de départ a changé.', false);\n","    else projet();\n"),
("  CTL = null;\n","  CTL = null;\n  PRJ = null;\n"))
ed('sources/page/partage.js',("  if (s.rep && s.sit !== 'rouverte') s.rep = false;\n",""))
ed('sources/page/plan.js',("    bt = (k, t, c = '') => `<button data-al=\"${k}\" class=\"${c}\">${t}</button>`;\n","    bt = (k, t, c = '') => `<button data-al=\"${k}\" class=\"${c}\">${t}</button>`,\n    pr = alerteProjet();\n  if (pr) h.push(pr);\n"),
("  if (k === 'voir') show('plan');\n","  if (k === 'voir') show('plan');\n  if (k === 'prj') voirProjet();\n  if (k === 'prjd') show('res');\n  if (k === 'rouv') {\n    situation('rouverte');\n    upd();\n  }\n"),
("  $('al').innerHTML = h.map(","""  /* v84 : une rue modifiée sans plan de sens uniques. Le bouton choisit le plan de sens uniques en cours et l'adapte aussitôt ; pour les filtres, la page dit pourquoi rien ne se recalcule. */
  if (S.rules.length && !S.sc)
    h.push("<span><b>Aucun plan n'est choisi.</b> L'outil peut chercher des sens uniques adaptés à vos modifications.</span>" + bt('cher', 'Chercher un plan', 'go2'));
  if (S.rules.length && S.sc > 1) h.push("<span><b>Ce plan ne s'adapte pas à vos modifications.</b> Seuls les plans de sens uniques se recalculent.</span>");
  $('al').innerHTML = h.map("""),
("  if (k === 'calc') recalcul();\n","""  if (k === 'calc') recalcul();
  if (k === 'cher') {
    if (RC) {
      RC.fin();
      RC = null;
    }
    S.eq = false;
    S.sc = 1;
    S.plan = null;
    upd();
    recalcul();
  }
"""),
("h.map(x => `<div>${x}</div>`).join('')","h.map((x, i) => `<div${pr && !i ? ' class=\"nonr\"' : ''}>${x}</div>`).join('')"))
ed('sources/page/detail.js',("        bilan() +\n","        projetPane() +\n        bilan() +\n"))
ed('sources/page/imprimer.js',("S.rep && 'projet avenue de la République'","S.rep && 'projet avenue de la République' + (ecartsProjet().length ? ' (non respecté)' : '')"),
("${s && S.sit === 'aujourdhui'","${s && !S.rep && S.sit === 'aujourdhui'"))
ed('sources/page/carte.js',("    if (!small) p.detour.forEach(","    const barre = ETS().some(x => x.action === 'ferme'); /* v84 : le détour n'est dessiné que s'il est ouvert */\n    if (!small && !barre) p.detour.forEach("),
("'Centre piéton : plus de voitures<br>Détour par la rue Ferragus'","'Centre piéton : plus de voitures<br>' + (barre ? 'Détour par la rue Ferragus fermé dans ce scénario' : 'Détour par la rue Ferragus')"))
ed('sources/page/fiche.js',("Ce projet est défini : il s'active en entier, sans réglage.</p>","Ce projet est défini : il s'active en entier, sans réglage.</p>${(l => (l.length ? `<div class=\"warn\" style=\"margin:0 0 10px\">Projet non respecté. ${motifsProjet(l).join(' ')}</div>` : ''))(ecartsProjet())}"))
ed('sources/page/guide.js',("vient de l'étude Systra, pas du Département.\"","vient de l'étude Systra, pas du Département. On peut l'activer avec n'importe quel autre choix. Si un choix le contredit, par exemple une traversée fermée pour toujours, une alerte dit lequel : le résultat est alors une hypothèse, pas le projet.\""))
t=open(R+'sources/page/style.css',encoding='utf8').read()
a="#al > div > span {\n  flex: 1 1 260px;\n}\n";assert t.count(a)==1
t=t.replace(a,a+"#al > .nonr {\n  background: color-mix(in srgb, var(--more) 14%, var(--paper));\n  box-shadow: inset 4px 0 0 var(--more);\n}\n#al .crt {\n  display: none;\n}\n/* téléphone : l'alerte tient sur une ligne ou deux, le détail est derrière « Pourquoi » */\n@media (max-width: 640px) {\n  #al .lgt,\n  #al [data-al='prj'],\n  #ask .nr {\n    display: none;\n  }\n  #al .crt {\n    display: inline;\n  }\n}\n");open(R+'sources/page/style.css','w',encoding='utf8').write(t)
# --- contrôle sur 12 autres tirages (ajouté à appliquer.py)
ed('sources/page/ordre.txt',('\neffets.js\n','\neffets.js\ncontrole.js\n'))
ed('sources/page/effets.js',
("      { ...(I ? effet(...I[q], IN.n) :","      { ...verifier(I ? effet(...I[q], IN.n) :"),
(" : effet(vif[q], marge(q), 1, 1)), carte: vif[q] },"," : effet(vif[q], marge(q), 1, 1), q), carte: vif[q] },"),
("  if (x.q.s < 0) return `Environ","  const pc = phraseControle(x.q);\n  if (pc) return pc + (v ? ` Il y aurait environ ${v}.` : '');\n  if (x.q.s < 0) return `Environ"),
("des rues de quartier n'est pas net.${v ?","des rues de quartier n'est pas net${nonNet(x.q)}.${v ?"),
("${x.s < 0 ? 'Baisse nette' : x.s > 0 ? 'Hausse nette' : 'Pas net'}</span><div class=\"l\">","${verdictEffet(x)}</span><div class=\"l\">"),
("'Un seul tirage. Marge habituelle des plans publiés.'}${note}</small>","'Un seul tirage. Marge habituelle des plans publiés.'}${x.alerte ? ` <b>${ctlTxt(x)}</b>` : ''}${note}</small>"),
("`trajets en voiture dans la ville ${pct(x.int.m)}`","`trajets en voiture dans la ville ${pct(x.int.dit.m)}`"),
("s'allongent d'environ ${pcA(x.int.m)} % (${mar(x.int.sd)}).","s'allongent d'environ ${pcA(x.int.dit.m)} % (${mar(x.int.dit.sd)})."),
("`petites rues ${pct(x.loc.m)}`","`petites rues ${pct(x.loc.dit.m)}`"),
("portent environ ${pcA(x.loc.m)} % de trafic en plus (${mar(x.loc.sd)}).","portent environ ${pcA(x.loc.dit.m)} % de trafic en plus (${mar(x.loc.dit.sd)})."))
ed('sources/page/reponse.js',("  if (on && !JO) {\n","  if (on && !JO) {\n    $('say').insertAdjacentHTML('beforeend', phraseTaille(x.q));\n"))
ed('sources/page/journee.js',("  return `${t} <button class=\"lk\" data-det=\"jour\">","  const cq = effets().q;\n  return `${t}${cq.alerte ? ` À l'heure de pointe, ${cq.ctl.n} autres tirages donnent ${pct(cq.ctl.m)} (${mar(cq.ctl.sd)}).` : ''} <button class=\"lk\" data-det=\"jour\">"))
ed('sources/page/detail.js',("          ? contrePane(","          ? controlePane(effets()) +\n            contrePane("))
ed('sources/page/imprimer.js',("<small>${e.s < 0 ? 'Baisse nette' : e.s > 0 ? 'Hausse nette' : 'Effet pas net'}</small></div>`,","<small>${verdictEffet(e).replace('Pas net', 'Effet pas net')}${e.alerte ? `. ${ctlTxt(e)}` : ''}</small></div>`,"))
ed('sources/donnees.py',("d['climat']={'parametres'","""# v84 : contrôle des cas publiés sur 12 autres tirages (controle_tirages.js). Ignoré s'il ne correspond plus aux plans.
CT=json.load(open(G+'controle_tirages.json')) if os.path.exists(G+'controle_tirages.json') else None
if CT:
    ok=True
    for k,x in d['sit']['sit'].items():
        for p in('pk','off'):
            for c,m in x['ms']['central'][p].items():
                v=CT['sit'].get(k,{}).get(p,{}).get(c);ok=ok and v is not None and abs(st.mean(v['q'][:CT['premiers']])-m['q_m'])<.02 and abs(st.mean(v['loc'][:CT['premiers']])-x['ind'][p][c]['loc'][0])<.02
    if ok: d['controleTirages']=CT
    else: print("ATTENTION : controle_tirages.json ne correspond plus aux plans, relancer controle_tirages.js")
d['climat']={'parametres'"""))
ed('sources/tests/effets.js',
("  return { m, s: k <","  return { m, sd: s, s: k <"),
("(async () => {\n  const b = await chromium","""/* v84 : verdict attendu après le contrôle sur les 12 autres tirages, refait à partir des 17 valeurs */
const retenu = (sit, p, c, q) => {
  const v = D.controleTirages.sit[sit][p][c][q],
    a = net(v.slice(0, 5)),
    k = net(v.slice(5)),
    g = Math.abs(a.m - k.m);
  const meme = a.s === k.s || g < 1 || (a.s > 0 && !k.s && k.m >= a.m);
  return { a, k, change: !meme, s: meme ? a.s : k.s > 0 ? 1 : 0, taille: meme && g >= 10 && g >= Math.min(a.sd, k.sd) };
};
(async () => {
  const b = await chromium"""),
("          s = x => (x[2]","          V = q => retenu(sit, prd === 'peak' ? 'pk' : 'off', c, q),\n          Q = V('q'),\n          s = x => (x[2]"),
("        vus.add('q' + s(I.q));","        vus.add('q' + s(I.q) + (Q.change ? '>' + Q.k.s : ''));\n        ok(t + ' : verdict des 5 tirages', Q.a.s === s(I.q));"),
("mots(say.split('.')[0].includes('Environ') ? say : say, s(I.q)) && (s(I.q) >= 0 || /^Environ/.test(say))","(Q.change && !Q.s ? (Q.a.s ? /n'est pas confirmée/ : /pas net sur les 5 .*baisse nette/).test(say) && !/^Environ/.test(say) : mots(say, Q.s) && (Q.s >= 0 || /^Environ/.test(say))) && (!Q.change || (say.match(/[\\d,]+ %/g) || []).some(x => Math.abs(parseFloat(x.replace(',', '.')) - Math.abs(Q.k.m)) <= (Math.abs(Q.k.m) < 10 ? 0.06 : 0.51))) && /Taille incertaine/.test(say) === Q.taille"),
("cartes[i].includes(s(I[q]) < 0 ? 'Baisse nette' : s(I[q]) > 0 ? 'Hausse nette' : 'Pas net')","cartes[i].includes(V(q).change && V(q).s !== s(I[q]) ? (V(q).s > 0 ? 'Hausse au contrôle' : 'Non confirmé') : s(I[q]) < 0 ? 'Baisse nette' : s(I[q]) > 0 ? 'Hausse nette' : 'Pas net') && cartes[i].includes('12 autres tirages : ') === (V(q).change || V(q).taille)"),
("s(I.int) <= 0 ||","V('int').s <= 0 ||"))
# --- programmes de résultats
ed('sources/situations.js',("ET=require('./etats.js'),RU=require('./rues.js');","ET=require('./etats.js'),RU=require('./rues.js'),CA=require('./cas.js');"),
("const VAR=L(D).variantes.liste.filter(v=>v.brins),CAS=k=>k==='chantier'?['0']:[...k==='definitive'?['0']:[],'1','2','3','4','5',...k==='rouverte'?['r']:[],...VAR.map(v=>v.id)];","const D0=L(D),CAS=k=>CA.liste(D0,k),LIRE=c=>CA.lire(D0,c);"),
("for(const eq of k==='chantier'?[0]:[0,1])","for(const eq of CA.reseaux(d,k))"),
("x[c==='4'||c==='5'?'b':'a'][p][c]","x[LIRE(c).eq?'b':'a'][p][c]"),
("for(const k of SIT){const T=","for(const k of SIT.filter(k=>CAS(k).length)){const T="),
("CAS(k).filter(c=>c!=='r')]","CAS(k).filter(c=>c[0]!=='r')]"),
("fs.writeFileSync(OUT,JSON.stringify(o))};","CA.ecrire(OUT,o,(s,z,meme)=>{for(const p of['pk','off']){meme(s.base[p],z.base[p]);for(const v of NIV)Object.assign(s.ms[v][p],z.ms[v][p]);Object.assign(s.ind[p],z.ind[p]);Object.assign(s.rues[p],z.rues[p]);for(const q of['local','coll'])Object.assign(s.transit[p][q],z.transit[p][q])}})};"),
("CAS(w.k).filter(c=>(c==='4'||c==='5')===!!w.eq)","CAS(w.k).filter(c=>LIRE(c).eq===!!w.eq)"),
("const va=VAR.find(v=>v.id===c),sc=va?1:c==='r'?0:c==='4'?2:c==='5'?3:+c;","const{va,sc,rep}=LIRE(c);"),("[],false,c==='r',c==='r',wm,v)","[],false,rep,rep,wm,v)"),
("r projet République (traversée rouverte seulement)","r et r1 projet République seul et avec les 12 sens uniques"))
ed('sources/tirages_rues.js',("ET=require('./etats.js'),","ET=require('./etats.js'),CA=require('./cas.js'),"),
("const cas=(d,k)=>[...k==='definitive'?['0']:[],'1','2','3','4','5',...k==='rouverte'?['r']:[],...d.variantes.liste.filter(v=>v.brins).map(v=>v.id)];","const cas=CA.liste;"),
("for(const eq of[0,1])file","for(const eq of CA.reseaux(d,k))file"),("R.find(r=>r.t===t&&r.k===k&&r.eq)[p]]","(R.find(r=>r.t===t&&r.k===k&&r.eq)||{})[p]]"),
("(c==='4'||c==='5'?x[1]:x[0])","(CA.lire(d,c).eq?x[1]:x[0])"),("fs.writeFileSync(OUT,JSON.stringify(o));console","CA.ecrire(OUT,o,(s,z,meme)=>{for(const p of['pk','off']){meme(s[p].ref,z[p].ref);Object.assign(s[p].cas,z[p].cas)}});console"),
("filter(c=>(c==='4'||c==='5')===!!w.eq)){const va=d.variantes.liste.find(v=>v.id===c&&v.brins),sc=va?1:c==='r'?0:c==='4'?2:c==='5'?3:+c;","filter(c=>CA.lire(d,c).eq===!!w.eq)){const{va,sc,rep}=CA.lire(d,c);"),("[],false,c==='r',c==='r',wm","[],false,rep,rep,wm"))
CD="const casDe = (d, k) => (k === 'chantier' ? ['0'] : [...(k === 'definitive' ? ['0'] : []), '1', '2', '3', '4', '5', ...(k === 'rouverte' ? ['r'] : []), ...d.variantes.liste.filter(v => v.brins).map(v => v.id)]);"
VS="const va = d.variantes.liste.find(x => x.id === c), sc = va ? 1 : c === 'r' ? 0 : c === '4' ? 2 : c === '5' ? 3 : +c;"
ed('sources/heures_tirages.js',(CD,"const CA = require('./cas.js'), casDe = CA.liste;"),("for (const eq of k === 'chantier' ? [0] : [0, 1])","for (const eq of CA.reseaux(d, k))"),("filter(c => (c === '4' || c === '5') === !!eq)","filter(c => CA.lire(d, c).eq === !!eq)"),
(VS,"const { va, sc, rep } = CA.lire(d, c);"),("[], false, c === 'r', c === 'r', wm","[], false, rep, rep, wm"),
("for (const k of SIT) { const s = (o.sit[k]","for (const k of SIT.filter(k => casDe(d, k).length)) { const s = (o.sit[k]"),
("fs.writeFileSync(OUT, JSON.stringify(o));","CA.ecrire(OUT, o, (s, z, meme) => { meme(s.ref, z.ref); Object.assign(s.cas, z.cas); });"))
ed('sources/climat_tirages.js',(CD,"const CA = require('./cas.js'), casDe = CA.liste;"),("(k === 'chantier' ? [0] : [0, 1]).forEach(eq","CA.reseaux(d, k).forEach(eq"),("&& (c === '4' || c === '5') === !!eq)","&& CA.lire(d, c).eq === !!eq)"),
(VS,"const { va, sc, rep } = CA.lire(d, c);"),("[], false, c === 'r', c === 'r', wm","[], false, rep, rep, wm"),
("      fs.writeFileSync(OUT, JSON.stringify(o));","      CA.ecrire(OUT, o, (s, z, meme) => { const x = Object.values(s)[0]; Object.values(z).forEach(l => l.forEach((r, t) => meme(x[t].co2.ref, r.co2.ref))); Object.assign(s, z); });"))
# --- assemblage
ed('sources/construire.sh',("python3 \"$H/textes.py\" \"$H/donnees_page.json\" \"$H/../calcul\"\n","python3 \"$H/textes.py\" \"$H/donnees_page.json\" \"$H/../calcul\"\npython3 \"$H/projet.py\" \"$H/donnees_page.json\" \"$H/../calcul/projet_republique_regles.json\"\n"),("la page v"+A,"la page v84"))
ed('sources/donnees.py',("['v']=='"+A+"'","['v']=='84'"))
import json
p=R+'sources/versions.json';V=json.load(open(p,encoding='utf8'));assert V[0]['v']==A
V.insert(0,json.load(open(F+'version.json',encoding='utf8')));json.dump(V,open(p,'w',encoding='utf8'),ensure_ascii=False,indent=1)
print('ok')
