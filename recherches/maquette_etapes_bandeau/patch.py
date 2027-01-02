import re
h=open('simulateur_v100.html').read()
a=h.index("  $('ask').innerHTML =\n"); z=h.index("  document.body.classList.toggle('brouillon', att);",a)
def rep(s,o,n):
    assert s.count(o)==1,(o,s.count(o)); return s.replace(o,n)
common="""
  const nv = S.rules.length + gardees().length + S.mel.filter(m => m.g).length, np = nListe() + S.mel.length - nv;
  const pas = (m, i, t, v) => `<button data-m="${m}" aria-haspopup="true"><i>${i}</i><span><small>${t}</small>${v}</span></button>`;
  const ctx = esc([Maj(PRD[b.prd][0]).replace("À l'heure", 'Heure'), SITS[b.sit][0], ...pj].join(', '));
  const T = b.d.niv > 0 ? `${NIV[b.d.niv].nom} : jusqu'à +${pcN(NIV[b.d.niv])} % de temps en voiture` : b.d.niv ? resume(b.d) : 'Ne rien ajouter à vos rues';
"""
A=common+"""
  const txt = att ? ['Lancer le calcul', 'Vos réglages ont changé'] : RC ? ['Calcul en cours', ''] : ['Améliorer le résultat', "L'outil cherche encore"];
  $('ask').innerHTML = pas('ctx', 1, 'Choisir la situation', ctx)
   + pas('ru', 2, 'Choisir vos rues (facultatif)', (nv ? plur(nv, 'choisie par vous', 'choisies par vous') : 'Aucune') + (np ? `, ${np} ${np > 1 ? 'proposées' : 'proposée'}` : ''))
   + pas('reg', 3, "Laisser l'outil compléter", esc(T))
   + `<button id="go" class="${att ? 'pret' : ''}" ${go ? '' : 'disabled'}><span>${txt[0]}${txt[1] ? `<small>${txt[1]}</small>` : ''}</span></button>`;
"""
B=common+"""
  const txt = att ? 'Lancer le calcul' : RC ? 'Calcul en cours' : 'Améliorer le résultat';
  $('ask').innerHTML = pas('ctx', 1, 'Choisir la situation', ctx)
   + pas('reg', 2, 'Choisir le niveau de changement', esc(T))
   + `<button id="go" class="${att ? 'pret' : ''}" ${go ? '' : 'disabled'}><i>3</i><span>${txt}</span></button>`
   + pas('ru', 4, 'Ajuster les rues', nv + np ? plur(nv + np, 'rue modifiée', 'rues modifiées') : 'Aucune rue modifiée');
"""
css="#ask.pas [data-m=ru]{background:#fff;color:#0b4da2}#ask.pas #go small{font-weight:500}@media(min-width:901px){#ask.pas #go{margin-inline-start:auto}}"
for n,c,x in (('A',A,css+"@media(max-width:600px){#ask.pas [data-m=ru],#ask.pas #go{width:100%}}"),('B',B,css.replace('margin-inline-start:auto','')) ):
    s=h[:a]+c+h[z:]
    s=rep(s,'<span class="nr"> (non respecté)</span>\'',"<span class=\"nr\"> (bloqué par ' + (l.some(x => x.par === 'ville') ? (S.sit === 'aujourdhui' ? 'les travaux' : 'la situation de départ') : l.some(x => x.par === 'plan') ? \"la proposition de l'outil\" : 'vos rues') + ')</span>'")
    i=s.index('</style>'); s=s[:i]+x+s[i:]
    open(f'{n}.html','w').write(s)
