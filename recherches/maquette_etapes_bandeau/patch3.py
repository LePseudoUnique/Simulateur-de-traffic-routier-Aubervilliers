h=open('simulateur_v100.html').read()
def rep(s,o,n,c=1):
    assert s.count(o)==c,(o,s.count(o)); return s.replace(o,n)
a=h.index("  $('ask').innerHTML =\n"); z=h.index("  document.body.classList.toggle('brouillon', att);",a)
C="""
  const bl = (m, t, v) => `<button data-m="${m}" aria-haspopup="true"><span><small>${t}</small>${v}</span></button>`;
  const gm = S.mel.filter(m => m.g), om = S.mel.filter(m => !m.g), nr = S.rules.length + gardees().length, no = S.prop.filter(p => !p.k).length;
  const lst = (r, M) => [r && plur(r, 'rue', 'rues'), M.filter(m => m.t === 'f').length && plur(M.filter(m => m.t === 'f').length, 'filtre', 'filtres'), M.some(m => m.t === 'v') && '20 km/h'].filter(Boolean).join(', ');
  const E_ = etatSug();
  const lg = att && b.d.niv ? ['Repenser les rues', 'Votre scénario a changé'] : !att && !RC && cherchable(b.d) ? ['Repenser les rues', "L'outil cherche mieux"] : att ? ['Lancer le calcul', 'Votre scénario a changé'] : RC ? ['Calcul en cours', ''] : ['Chercher mieux', "L'outil essaie encore"];
  $('ask').innerHTML = `<span class="gr" role="group" aria-label="Votre scénario"><b class="gt"><i>1</i>Votre scénario <em>ce que vous décidez</em><u>${esc([Maj(PRD[b.prd][0]).replace("À l'heure", 'Heure'), SITS[b.sit][0], b.rep && 'République', b.l15 && 'ligne 15', lst(nr, gm)].filter(Boolean).join(', '))}</u></b><span class="gb">`
   + bl('ctx', 'Ville et heure', esc(Maj(PRD[b.prd][0]).replace("À l'heure", 'Heure') + ', ' + SITS[b.sit][0]))
   + bl('pj', 'Projets', [b.rep && 'République', b.l15 && 'Ligne 15'].filter(Boolean).join(', ') || 'Aucun')
   + bl('ru', 'Vos changements de rues', lst(nr, gm) || 'Aucun') + `</span></span>`
   + `<span class="gr out" role="group" aria-label="Ce que l'outil suggère"><b class="gt"><i>2</i>Ce que l'outil suggère <em>repensé à chaque calcul, pour votre scénario</em><u>${esc([b.d.niv > 0 ? 'Niveau ' + NIV[b.d.niv].nom.toLowerCase() : b.d.niv ? 'Réglage fin' : 'Aucune suggestion', lst(no, om) + (E_ ? ` (${E_[1]})` : '')].filter(Boolean).join(', '))}</u></b><span class="gb">`
   + bl('reg', 'Niveau de changement', esc(b.d.niv > 0 ? `${NIV[b.d.niv].nom} (+${pcN(NIV[b.d.niv])} % de trajet au plus)` : b.d.niv ? 'Réglage fin' : 'Aucune suggestion'))
   + bl('sug', 'Rues suggérées', `${lst(no, om) || 'Aucune'}${E_ ? ` <span class="et ${E_[0]}">${E_[1]}</span>` : ''}`)
   + `<button id="go" class="${att ? 'pret' : ''}" ${go ? '' : 'disabled'}><span>${lg[0]}${lg[1] ? `<small>${lg[1]}</small>` : ''}</span></button></span></span>`;
  $('ask').querySelectorAll('.gr').forEach((g, i) => { g.classList.toggle('ouv', window.GO_ === i); g.querySelector('.gt').onclick = () => { window.GO_ = window.GO_ === i ? null : i; ask(); }; });
"""
s=h[:a]+C+h[z:]
s=rep(s,"m === 'ctx' || m === 'reg' || m === 'ru')","['ctx','reg','ru','sug','pj'].includes(m))")
s=rep(s,"  if (m === 'ru') menuListe(el);","  if (m === 'ru' || m === 'sug') menuListe(el);")
s=rep(s,"mopen === 'ru' || mopen === 'reg'","mopen === 'ru' || mopen === 'sug' || mopen === 'reg'")
s=rep(s,"    (nv ? `<h3>Choisies par vous","    (nv && mopen === 'ru' ? `<h3>Choisies par vous")
s=rep(s,"(no ? `<h3>Proposées par l'outil (${no})</h3><p>La prochaine simulation repart d'elles et peut les changer. Gardez celles qui vous vont.</p>`","(no && mopen === 'sug' ? `<h3>Suggérées par l'outil (${no})</h3><p><b>${etatSug()?.[2] || ''}</b></p><p>Gardez celles qui vous vont : elles passent dans votre scénario et l'outil n'y touche plus. Les autres peuvent changer au prochain calcul.</p>`")
s=rep(s,"    `<div style=\"padding:8px 10px 4px\"><input type=\"search\" id=\"find\"","    (mopen === 'sug' ? '<div id=\"hits\"></div>' : '') + `<div ${mopen === 'sug' ? 'hidden' : ''} style=\"padding:8px 10px 4px\"><input type=\"search\" id=\"find\"")
s=rep(s,'aria-label="Chercher une rue à modifier"></div><div id="hits"></div>`','aria-label="Chercher une rue à modifier"></div>${mopen === \'sug\' ? \'\' : \'<div id="hits"></div>\'}`')
s=rep(s,"${no ? '<button class=\"txt\" data-k=\"ptout\">","${no && mopen === 'sug' ? '<button class=\"txt\" data-k=\"ptout\">")
s=rep(s,"(S.laisse.length ? `","(S.laisse.length && mopen === 'ru' ? `")
s=rep(s,"    (nv + no ? '' : '<p>Aucune rue modifiée.","    ((mopen === 'sug' ? no : nv) ? '' : mopen === 'sug' ? '<p>Aucune suggestion pour le moment.</p>' : '<p>Aucune rue modifiée par vous.")
s=rep(s,"(el.querySelector('[aria-checked=true]') || el.querySelector('button,input'))","(el.querySelector('[aria-checked=true]') || [...el.querySelectorAll('button,input')].find(x => x.offsetParent))")
FN='''/* liste juste avant le calcul, pour dire ce qui a changé */
let PRE_ = null;
const notePre = () => (PRE_ = { p: Object.fromEntries(S.prop.map(p => [p.n, sensP(p)])), m: S.mel.map(m => ({ ...m })) });
function diffSug() {
  if (!PRE_) return { plus: [], moins: [], autre: [], mel: [] };
  const a = PRE_.p, b = Object.fromEntries(S.prop.map(p => [p.n, sensP(p)])), F = l => melF(l).map(melCle), fa = F(PRE_.m), fb = F(S.mel), p = fb.filter(k => !fa.includes(k)).length, m = fa.filter(k => !fb.includes(k)).length, va = melV(PRE_.m), vb = melV(S.mel);
  return { plus: Object.keys(b).filter(n => !(n in a)), moins: Object.keys(a).filter(n => !(n in b)), autre: Object.keys(b).filter(n => n in a && a[n] !== b[n]), mel: [p && plur(p, 'filtre ajouté', 'filtres ajoutés'), m && plur(m, 'filtre retiré', 'filtres retirés'), va !== vb && (!vb ? '20 km/h retiré' : va ? '20 km/h modifié' : '20 km/h ajouté')].filter(Boolean) };
}
/* état de la liste suggérée */
function etatSug() {
  const P = S.plan, x = P && diffSug(), nb_ = x ? x.plus.length + x.autre.length + x.moins.length + x.mel.length : 0,
    f = x ? [x.plus.length && plur(x.plus.length, 'nouvelle rue', 'nouvelles rues'), x.autre.length && plur(x.autre.length, 'sens changé', 'sens changés'), x.moins.length && plur(x.moins.length, 'rue retirée', 'rues retirées'), ...x.mel].filter(Boolean) : [];
  if (RC) return ['cours', `en cours, ${Math.floor(RC.p * 100)} %`, "L'outil repense ces rues pour votre scénario. La liste changera s'il trouve nettement mieux."];
  if (!brou().d.niv) return null;
  if (enAttente()) return ['att', 'à repenser', "Votre scénario a changé depuis cette liste. Lancez le calcul : l'outil cherchera de nouveau dans toute la ville."];
  if (P && P.garde && !nb_) return ['ok', 'confirmées', "L'outil a cherché d'autres rues pour votre scénario et n'a rien trouvé de nettement mieux. Cette liste reste la meilleure trouvée."];
  if (P) return ['ok', 'repensées' + (nb_ ? ' : ' + plur(nb_, 'changement', 'changements') : ''), "L'outil a repensé cette liste pour votre scénario" + (f.length ? ' : ' + f.join(', ') : '') + '.' + (x.moins.length ? ' Retirées : ' + esc(x.moins.join(', ')) + '.' : '')];
  return S.sc === 1 ? ['dep', 'pré-suggestion', "C'est une pré-suggestion, préparée à l'avance pour la ville d'aujourd'hui, à l'heure de pointe. Ajoutez un projet ou une rue, puis lancez le calcul : l'outil cherchera de nouveau dans toute la ville et changera la liste s'il trouve mieux."] : ['dep', 'pas encore repensées', "Cette liste n'a pas encore été repensée pour votre scénario. Lancez le calcul."];
}
'''
s=rep(s,"function ask() {\n",FN+"function ask() {\n")
s=rep(s,"  hor = setInterval(avance, 1000);\n  alertes();","  hor = setInterval(avance, 1000);\n  ask();\n  alertes();")
s=rep(s,"  z.querySelector('progress').value = RC.p;","  z.querySelector('progress').value = RC.p;\n  document.querySelector('#ask .et') && (document.querySelector('#ask .et').textContent = etatSug()[1]);")
s=rep(s,"<button data-k=\"psee:${i}\">${esc(p.n)}<small>","<button data-k=\"psee:${i}\">${esc(p.n)}${!p.k && S.plan && !enAttente() && PRE_ ? (!(p.n in PRE_.p) ? '<span class=\"neu\">Nouvelle</span>' : PRE_.p[p.n] !== sensP(p) ? '<span class=\"neu\">Sens changé</span>' : '') : ''}<small>")
s=rep(s,"? ['Chercher encore mieux', 1]","? ['Repenser les rues', 1]")
s=rep(s,"enAttente() ? ['Lancer la simulation', 1]","enAttente() ? [brou().d.niv ? 'Repenser les rues' : 'Lancer le calcul', 1]")
s=rep(s,'  RCE = null;\n  absorber();','  RCE = null;\n  notePre();\n  absorber();')
# projets : menu à part
i=s.index("    '</div><h3>Avec quels projets ?</h3>' +"); j=s.index("    '<div class=\"pied\"><button class=\"btn\" data-k=\"vreg\">",i)
pro=s[i:j]; s=s[:i]+"    '</div>' +\n"+s[j:]
i=s.index("  if (m === 'pj')\n"); j=s.index("  if (m === 'ru' || m === 'sug')",i)
s=s[:i]+"  if (m === 'pj') { const b = brou(); el.innerHTML ="+pro.replace("'</div><h3>","'<h3>").rstrip().rstrip('+')+"; }\n"+s[j:]
s=rep(s,"  menu(k === 'dniv' ? 'reg' : 'ctx');","  menu(k === 'dniv' ? 'reg' : k === 'dl15' || k === 'drep' ? 'pj' : 'ctx');")
s=rep(s,"#ask [data-m=ctx] > span'","#ask [data-m=pj] > span'")
s=rep(s,'<span class="nr"> (non respecté)</span>\'',"<span class=\"nr\"> (bloqué par ' + (l.some(x => x.par === 'ville') ? (S.sit === 'aujourdhui' ? 'les travaux' : 'la ville de départ') : l.some(x => x.par === 'plan') ? 'une suggestion' : 'vos rues') + ')</span>'")
css="""#ask.pas{gap:14px;font-size:16px}#ask .gr{display:flex;flex-direction:column;gap:7px;padding:9px 10px 10px;border-radius:10px;background:#ffffff1c;flex:1 1 auto}
#ask .gr.out{background:none;box-shadow:inset 0 0 0 1.5px #ffffff66}#ask .gt{font-size:16px;color:#fff;display:flex;align-items:center;gap:8px}#ask .gt em{font-style:normal;font-weight:400;font-size:14.5px}
#ask .gt i{width:24px;height:24px;line-height:26px;font-size:14px;background:#fff;color:#0b4da2}#ask .gb{display:flex;gap:7px;flex:1}#ask.pas .gb button{padding:6px 11px 5px;flex:1 1 auto}#ask.pas .gb [data-m=ru]{background:#fff;color:#0b4da2}
#ask.pas #go small{font-weight:500}#ask .et{display:inline-block;margin-inline-start:4px;padding:1px 8px 0;border-radius:99px;font-size:13.5px;font-weight:600;background:#dfe9f7;color:#0b4da2}#ask .et.att{background:#ffd23f;color:#14181f}#ask .et.ok{background:#0b6e4f;color:#fff}#ask .et.cours{background:#14181f;color:#fff}#menu .neu{display:inline-block;margin-inline-start:6px;padding:0 7px;border-radius:99px;background:#0b6e4f;color:#fff;font-size:13px;font-weight:600}
#ask .gt u{display:none}@media(max-width:1100px){#ask.pas{flex-direction:column}}
@media(max-width:640px){#ask.pas{gap:6px;flex-wrap:nowrap}#ask .gr{padding:7px 9px}#ask .gt{display:grid;grid-template-columns:24px 1fr 12px;gap:0 8px;cursor:pointer;line-height:1.25}#ask .gt em{display:none}#ask .gt i{grid-row:1/3}#ask .gt u{display:block;text-decoration:none;font-weight:400;font-size:14.5px;grid-column:2}#ask .gt::after{content:'';grid-column:3;grid-row:1/3;width:8px;height:8px;border:solid;border-width:0 2px 2px 0;transform:rotate(45deg)}#ask .gr.ouv .gt::after{transform:rotate(225deg)}#ask .gb{flex-wrap:wrap;gap:5px}#ask .gr:not(.ouv) .gb button[data-m]{display:none}#ask.pas .gb button{width:auto;padding:4px 9px 3px}#ask.pas .gb [data-m=ctx],#ask.pas .gb [data-m=reg],#ask.pas #go{flex:1 0 100%}#ask.pas #go small{display:inline;margin-inline-start:8px}}"""
i=s.index('</style>'); s=s[:i]+css+s[i:]
open('D.html','w').write(s)
