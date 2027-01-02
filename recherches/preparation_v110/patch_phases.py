"""python3 patch_phases.py <dossier de la version copiée> : ajoute les phases de réalisation d'un plan. S'arrête sans rien écrire si un repère manque."""
import os, shutil, sys
V = sys.argv[1]; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ajouts'); F = {}
lit = lambda p: F.get(p) or open(os.path.join(V, p), encoding='utf8').read()
def rep(p, o, n):
    s = lit(p)
    if s.count(o) != 1: sys.exit(f'{p} : {s.count(o)} fois « {o[:90]} »')
    F[p] = s.replace(o, n)
J = 'sources/page/'
rep(J + 'ordre.txt', '../dosage.js\n', '../dosage.js\n../phases_ordre.js\n'); rep(J + 'ordre.txt', '\nrideau.js\n', '\nrideau.js\nphases.js\n')
N = 'python3 "$H/niveaux.py" "$H/donnees_page.json" "$H/niveaux.csv" "$H/niveaux_mesures.json"\n'
rep('sources/construire.sh', N, N + 'python3 "$H/phases.py" "$H/donnees_page.json" "$H/phases_mesures.json"\n')
rep('sources/construire.sh', 'Adresses plus récentes :', 'Phases du plan : phases_calcul.js, à relancer dans les mêmes cas. Adresses plus récentes :')
# moteur : mémoire plus longue, barre des phases mise à jour à chaque calcul
rep(J + 'calcul.js', "garder(RESU, JSON.stringify(d), m, 10);", "garder(RESU, JSON.stringify(d), m, 24);")
rep(J + 'calcul.js', "garder(RESU, c, m, 10);", "garder(RESU, c, m, 24);")
rep(J + 'calcul.js', "  if (d === voulu) {\n    voulu = null;\n    if (!JO) recevoir(m);", "  if (PH) {\n    phBarre();\n    if (d !== voulu) phReponse();\n  }\n  if (d === voulu) {\n    voulu = null;\n    if (!JO) recevoir(m);")
rep(J + 'calcul.js', "  presPret();\n}", "  presPret();\n  phLien();\n}")
# calcul rapide d'un état, rue par rue
rep(J + 'actualiser.js', "  if (m.k === 'chef')", "  if (m.k === 'phases') o = A.map(E => m.l.map(s => { E.r0 ??= E.evalPlan([], REF, 12); const x = s.ref ? E.r0 : E.evalPlan(s.b, rg(s.ctx), 12), f = new Float64Array(n); x.tot.forEach((v, i) => { const c = S0.edges[i][13]; if (c >= 0) f[c] += v; }); return { q: pct(x.q, E.r0.q), f }; })); /* v110, phases.js */\n  if (m.k === 'chef')")
# le plan entier pour le bandeau et le lien ; une modification referme les phases
rep(J + 'reglages.js', "function ask() {\n", "function ask() {\n  if (PH && !PH.entier) return phEntier(ask);\n")
rep(J + 'reglages.js', "  if (JO) journee(false);\n  shut();", "  if (JO) journee(false);\n  if (PH) phases(false);\n  shut();")
rep(J + 'phrase.js', "function upd(lance) {\n", "function upd(lance) {\n  if (PH) phases(false);\n")
rep(J + 'phrase.js', "function save() {\n", "function save() {\n  if (PH) phases(false);\n")
rep(J + 'phrase.js', "function undo() {\n", "function undo() {\n  if (PH) phases(false);\n")
rep(J + 'liste.js', "function reprendre(no) {\n", "function reprendre(no) {\n  if (PH) phases(false);\n")
rep(J + 'liste.js', "  if (JO || PR || !B || enAttente()) return;", "  if (JO || PH || PR || !B || enAttente()) return;")
rep(J + 'liste.js', "  const p = S.prop[i];\n  return `<div class=\"warn\">", "  const p = S.prop[i];\n  if (PH) return `<div class=\"warn\">Phase ${PH.rep?.['p' + p.n] ?? ''} : sens unique ${esc(sensP(p))}.</div>`;\n  return `<div class=\"warn\">")
rep(J + 'plan.js', "  else if (recal() && !enAttente()) h.push(reponseTxt());", "  else if (recal() && !PH && !enAttente()) h.push(reponseTxt());")
rep(J + 'climat.js', "  if (JO) return null;\n  const d = { ...demande(S), nul: 1 }", "  if (JO || PH) return null;\n  const d = { ...demande(S), nul: 1 }")
# partage
rep(J + 'partage.js', "function lienCode() {\n", "function lienCode() {\n  if (PH && !PH.entier) return phEntier(lienCode);\n")
rep(J + 'partage.js', "  return p.toString();\n}", "  if (phCode()) p.set('phases', phCode());\n  return p.toString();\n}")
rep(J + 'partage.js', "  const meme = g('v') === VERSION;", "  o.ph = phLire(g('phases'));\n  const meme = g('v') === VERSION;")
rep(J + 'partage.js', "function lienSuite(o) {\n", "function lienSuite(o) {\n  PHL = o.ph || null;\n  phLien();\n")
rep(J + 'partage.js', "  if (PR) presFin(false);\n  journee(false);", "  if (PR) presFin(false);\n  if (PH) phases(false);\n  journee(false);")
rep(J + 'partage.js', "${esc(phraseNue())}</p>", "${esc(phEntier(phraseNue))}${PH?.rep ? ` En ${PH.n} phases, la phase affichée est comprise dans le lien.` : ''}</p>")
# impression
rep(J + 'imprimer.js', "S.prop.some(p => p.k && p.n === nomB(e)) ? ' (choisi)' : ''", "S.prop.some(p => p.k && p.n === nomB(e)) ? (PH ? ', cette phase' : ' (choisi)') : ''")
rep(J + 'imprimer.js', "function impEffets() {\n", "function impEffets() {\n  if (PH?.rep && PH.k) return phEtat(PH.k) || effets();\n")
rep(J + 'imprimer.js', "r = on ? rues() : { plus: [], moins: [], n: 1 },", "r = on ? (PH?.rep && PH.k && phEtat(PH.k)) || rues() : { plus: [], moins: [], n: 1 },")
rep(J + 'imprimer.js', "`<h1>${esc(impTitre())}</h1><p class=\"iq\">", "`<h1>${esc(PH?.rep ? `${PH.k ? `Phase ${PH.k} sur ${PH.n}` : 'Avant la phase 1'} : ${impTitre().replace(/^./, x => x.toLowerCase())}` : impTitre())}</h1><p class=\"iq\">")
rep(J + 'imprimer.js', "    `<div class=\"ih\"><div>${impCarte(plan)}", "    (PH?.rep ? `<table class=\"iph\"><tr><th>Phase</th><th>À modifier</th><th>Transit de quartier</th></tr>${Array.from({ length: PH.n }, (_, i) => `<tr${i + 1 === PH.k ? ' class=\"ici\"' : ''}><td>${i + 1}</td><td>${phDe(i + 1).map(e => esc(e.nom)).join(', ') || 'Aucun changement'}</td><td>${(x => (x ? (x.q.s ? pct(x.q.m) : 'pas net') : ''))(phEtat(i + 1))}</td></tr>`).join('')}</table>` : '') +\n    `<div class=\"ih\"><div>${impCarte(plan)}")
# carte et légende
rep(J + 'couches.js', "const ech = f => (JO ?", "const ech = f => (PH?.rep ? Math.max(f(B), ...Array.from({ length: PH.n }, (_, i) => RESU.get(JSON.stringify(phS(i + 1).d))).filter(m => m?.b).map(m => f(m.b))) : JO ?")
rep(J + 'carte.js', "        sign('filter', f),\n        f,\n        'Filtre modal, '", "        sign('filter', f, PH && x.neuf ? {} : null),\n        f,\n        'Filtre modal, '")
rep(J + 'carte.js', "mark(c.coords[c.coords.length >> 1], sign(r.action, s + 4, r), s + 4, esc(r.nom) + '<br>' + ACT[r.action] + ' (votre essai)'", "mark(c.coords[c.coords.length >> 1], PH?.rep && PH.rep['r' + r.key] !== PH.k ? sign(r.action, s + 4, r).replace('#ffcf00', '#fff') : sign(r.action, s + 4, r), s + 4, esc(r.nom) + '<br>' + ACT[r.action] + ' (votre essai)'")
rep(J + 'etat.js', "subst: m.subst, voisin: m.voisin, k: m.k })", "subst: m.subst, voisin: m.voisin, k: m.k, neuf: m.g })")
rep(J + 'legende.js', "if (S.rules.length || gardees().length) k.push([sign('oneway', 22, { direction: 'we' }), 'Choisi par vous (bord jaune)']);", "if (PH?.rep) PH.k && k.push([sign('oneway', 22, { direction: 'we' }), 'Posé pendant cette phase (bord jaune)']);\n    else if (S.rules.length || gardees().length) k.push([sign('oneway', 22, { direction: 'we' }), 'Choisi par vous (bord jaune)']);")
# réponse et détail
rep(J + 'reponse.js', "function answer() {\n  alertes();\n", "function answer() {\n  alertes();\n  if (PH) return phReponse();\n")
rep(J + 'reponse.js', "</span>${pistes()}</div>`;", "</span>${phPossible() ? '<button class=\"bph\" id=\"b_ph\">Réaliser en plusieurs phases</button>' : ''}${pistes()}</div>`;")
rep(J + 'detail.js', "  ['reg', 'Réglages', 'mod',", "  ['pha', 'Phases', 'mod', 'Poser un plan en plusieurs fois, et dans quel ordre.', 'ouvert'],\n  ['reg', 'Réglages', 'mod',")
rep(J + 'detail.js', "  reg: regPage,\n", "  pha: () => phPane(),\n  reg: regPage,\n")
rep(J + 'page.html', '<footer aria-live="polite">', '<section id="phases" aria-label="Réaliser le plan en plusieurs phases" hidden><div id="phh"></div><button id="phx" class="x" aria-label="Fermer les phases">×</button><div id="phf" role="group" aria-label="Phases"></div><p class="pn" id="phn"></p></section>\n<footer aria-live="polite">')
rep('sources/tests/tous.sh', '"etapes_bandeau $Z"', '"etapes_bandeau $Z" "phases $Z ordi" "phases $Z tel"')
F[J + 'style.css'] = lit(J + 'style.css').rstrip('\n') + '\n\n' + open(os.path.join(A, 'sources/page/phases.css'), encoding='utf8').read()
for p, s in F.items(): open(os.path.join(V, p), 'w', encoding='utf8').write(s)
for r, _, fs in os.walk(A):
    for f in fs:
        if f == 'phases.css': continue
        q = os.path.join(V, os.path.relpath(os.path.join(r, f), A)); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copy(os.path.join(r, f), q)
print('phases posées :', len(F), 'fichiers modifiés')
