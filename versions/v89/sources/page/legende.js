const sw = (c, h, n) => `<svg width="34" height="12"><path d="M2 6h30" stroke="var(${c})" stroke-width="${h}" stroke-linecap="round"/></svg>`;
function legend() {
  const l = S.lens,
    g = $('leg');
  let h = '';
  if (l === 'delta')
    h = changed()
      ? `<h2>Voitures en plus ou en moins</h2><div class="k">${sw('--less', 7)} Rue allégée</div><div class="k">${sw('--more', 7)} Rue plus chargée</div><p>Trait le plus épais : ${vh(scale)} véhicules par heure d'écart avec la situation de départ. Les écarts sous ${vh(cut)} sont masqués.</p>`
      : '<h2>Rien à comparer</h2><p>Choisissez un aménagement dans la phrase, ou cliquez une rue.</p>';
  if (l === 'com') h = B ? comLeg() : '<h2>Commerces</h2><p style="display:block">Calcul en cours.</p>';
  if (l === 'trafic')
    h = `<h2>Voitures par heure</h2><div class="k">${sw('--lo', 2)} Peu</div><div class="k">${sw('--hi', 9)} Beaucoup, jusqu'à ${vh(scale)}</div><p>Trafic simulé par le modèle, pas compté.${S.rid ? ' Même échelle des deux côtés du rideau.' : ''}</p>`;
  if (l === 'bou') h = B ? bouLeg() : '';
  if (l === 'fond') h = '';
  const ov = [];
  if (l !== 'orig' && l !== 'hab' && ETS().some(x => x.action === 'ferme'))
    ov.push(
      `<div class="k"><svg width="34" height="12"><path d="M2 6h30" stroke="#c3161c" stroke-width="4" stroke-dasharray="2 7"/></svg> ${DEF() ? 'Fermeture testée' : 'Fermée pour travaux'}</div>`,
    );
  if (on('amen') && l !== 'hab') {
    const k = [];
    if (S.sc === 1 || S.prop.length) k.push([sign('oneway', 22), 'Sens unique'], ...(S.sc === 1 && VA().boucles?.length ? [[sign('tourne', 22), 'Tourner obligatoire']] : []));
    if (S.sc >= 2 && (S.sc !== 6 || S.dose.nf)) k.push([sign('filter', 22), 'Filtre modal'], [sign('twoway', 22), 'Passage à double sens']);
    if (S.sc === 3 || DOSE_()?.v) k.push(['<svg width="22" height="12"><path d="M1 6h20" stroke="#4a86d8" stroke-width="4"/></svg>', 'Zone à 20 km/h']);
    if (S.rep)
      k.push(
        [sign('pieton', 22), 'Centre piéton'],
        ['<svg width="22" height="12"><path d="M1 6h20" stroke="var(--ink)" stroke-width="4"/></svg>', 'Voie auto, vers les Quatre-Chemins'],
        [
          '<svg width="22" height="12"><path d="M1 6h20" stroke="#0b4da2" stroke-width="4" stroke-dasharray="6 3"/></svg>',
          'Couloir bus, vers la Mairie',
        ],
        ['<svg width="22" height="12"><path d="M1 6h20" stroke="var(--mute)" stroke-width="3" stroke-dasharray="2 4"/></svg>', 'Piste cyclable'],
      );
    if (S.l15)
      k.push([
        '<svg width="22" height="12"><path d="M1 6h20" stroke="var(--plum)" stroke-width="4" stroke-dasharray="6 3"/></svg>',
        'Métro ligne 15',
      ]);
    if (S.rules.length || gardees().length) k.push([sign('oneway', 22, { direction: 'we' }), 'Choisi par vous (bord jaune)']);
    if (S.rules.some(r => r.action === 'ferme')) k.push([sign('ferme', 22), 'Rue fermée']);
    if (k.length || (l === 'fond' && !PR))
      ov.push(
        '<h2>Aménagements</h2>' +
          (k.map(x => `<div class="k">${x[0]} ${x[1]}</div>`).join('') ||
            '<p style="display:block">Rien pour l\'instant. Choisissez un aménagement dans la phrase, ou cliquez une rue.</p>'),
      );
  }
  if (animOn()) ov.unshift(animLeg());
  if (l === 'orig') h = oLeg();
  if (l === 'enjeu')
    h = `<h2>Où agir en premier</h2><div class="k">${sw('--st', 2)} Enjeu faible</div><div class="k">${sw('--plum', 9)} Enjeu fort</div><p>Note sur 100 : accidents (45), transit (25), écoles et parcs proches (30).</p>`;
  if (l === 'terrain') h = legTerrain();
  if (on('direct')) ov.push(legDirect());
  if (on('mailles'))
    ov.push(
      `<h2>${D.sb.filter(x => x.t === 'poly').length} quartiers à apaiser</h2><p style="display:block">Découpage du modèle, entre les grands axes : de 13 à 33 hectares par quartier.</p>`,
    );
  if (on('shop'))
    ov.push(
      `<h2>${K.commerces.length} commerces repérés</h2><div class="k">${boutSvg('--shop')} Commerce</div><p style="display:block">Boutiques, restaurants et services employeurs, base Sirene de décembre 2026.</p>`,
    );
  if (l === 'hab') {
    const n = { ok: 0, mid: 0, ko: 0 };
    HQ.forEach(q => q.menages && n[q.f]++);
    h = `<h2>Voitures des habitants</h2><div class="hk">${[
      ['Moins de 400', 1],
      ['400 à 599', 2],
      ['600 à 799', 3],
      ['800 et plus', 4],
    ]
      .map(
        x =>
          `<div class="k"><svg width="22" height="14"><rect width="22" height="14" rx="2" fill="${mix('--lo', '--hi', [0, 0.12, 0.4, 0.7, 1][x[1]])}" fill-opacity=".85"/></svg> ${x[0]}</div>`,
      )
      .join(
        '',
      )}</div><p style="display:block">Environ ${nf(Math.round(HQ.reduce((a, q) => a + q.voitures, 0) / 50) * 50)} voitures. Recensement INSEE 2023, ${HQ.length} quartiers. Touchez un quartier pour le détail.</p><details><summary>Fiabilité</summary>${[
      ['ok', 'Chiffre utilisable seul'],
      ['mid', 'À regrouper avec ses voisins'],
      ['ko', 'Quartier atypique, à prendre avec prudence'],
    ]
      .map(x => `<div class="k">${relI(x[0], 16)} ${x[1]} <b>${n[x[0]]}</b></div>`)
      .join('')}</details>`;
  }
  if (on('fiab') || on('portes')) {
    const n = { ok: 0, mid: 0, ko: 0 };
    [...(on('fiab') ? CG.map(g => g[0]) : []), ...(on('portes') ? D.gpt : [])].forEach(x => n[x.f]++);
    ov.push(
      '<h2>' +
        [on('fiab') && 'Comptages', on('portes') && 'Entrées de ville'].filter(Boolean).join(' et ').replace('et E', 'et e') +
        '</h2>' +
        Object.keys(REL)
          .map(
            k =>
              `<label class="k"><input type="checkbox" data-rel="${k}" ${relShow[k] ? 'checked' : ''}>${relI(k, 20)} ${REL[k][1]} <b>${n[k]}</b></label>`,
          )
          .join('') +
        (on('portes') ? '<p>Une entrée prend la couleur de son sens le moins fiable.</p>' : ''),
    );
  }
  if (on('portes')) {
    const t = D.gates.slice(0, 8);
    ov.push(
      `<p style="display:block">${esc(D.gtot.split(' Autoroute')[0].replace('Voirie urbaine communale (hors A86) : ', 'Hors A86 : '))} Les couleurs disent d'où vient chaque valeur.</p><details><summary>Principales portes</summary><div class="scroll"><table><tr><th>Porte</th><th class="n">Entrées/j</th><th class="n">Simulé/h</th></tr>${t.map(x => `<tr><td>${x.fe ? relI(x.fe, 14) + ' ' : ''}${esc(x.nom)}</td><td class="n">${nf(x.ent * (S.l15 && x.rel >= 1 ? 1 - x.rel / 100 : 1))}</td><td class="n">${B && B.ev.gateInH ? nf(B.ev.gateInH[x.g] || 0) : ''}</td></tr>`).join('')}</table></div></details>`,
    );
  }
  if (on('acc')) {
    const z = zones(),
      sel = D.acc.filter(r => A.g[r[4]] && r[2] >= A.y0 && r[2] <= A.y1 && (A.mode === 'grid' || A.m[r[3]])),
      n = [0, 0, 0];
    sel.forEach(r => n[r[4]]++);
    const y = v => Array.from({ length: YR[1] - YR[0] + 1 }, (_, i) => `<option ${YR[0] + i === v ? 'selected' : ''}>${YR[0] + i}</option>`).join('');
    const was = g.querySelector('details.ac')?.open;
    ov.push(
      `<h2>${nf(sel.length)} victimes de ${A.y0} à ${A.y1}</h2>${A.mode === 'grid' ? `<p style="display:block">${kill(n)}</p>` : gravLeg(n)}${
        A.mode === 'grid'
          ? '<ol>' +
            z
              .slice(0, 3)
              .map((c, i) => `<li><button data-z="${c.c}">${esc(c.nom)}</button></li>`)
              .join('') +
            `</ol><p style="display:block">Un cercle réunit les victimes à moins de ${ZONE.rayon} m d'un même point. Chaque victime compte une seule fois. De loin, les cercles voisins sont réunis.</p>`
          : ''
      }<details class="ac" ${was ? 'open' : ''}><summary>Affiner</summary><label><input type="radio" name="am" value="grid" ${A.mode === 'grid' ? 'checked' : ''}> Par zone</label><label><input type="radio" name="am" value="pts" ${A.mode === 'pts' ? 'checked' : ''}> Chaque victime</label>${GRAV.map((g, i) => `<label><input type="checkbox" data-g="${i}" ${A.g[i] ? 'checked' : ''}> ${A.mode === 'pts' ? gravSvg(i) : ''} ${g.nom}</label>`).join('')}<label>De <select id="y0">${y(A.y0)}</select> à <select id="y1">${y(A.y1)}</select></label>${A.mode === 'grid' ? `<label style="display:block">Gravité minimale d'une zone : ${A.min}<input type="range" id="amin" min="1" max="30" value="${A.min}"></label>` : '<p style="display:block">Couleur : mode de déplacement</p>' + D.modes.map((t, i) => `<label><input type="checkbox" data-md="${i}" ${A.m[i] ? 'checked' : ''}><svg width="12" height="12"><circle cx="6" cy="6" r="6" fill="${MC[i]}"/></svg> ${esc(t)}</label>`).join('')}</details>`,
    );
  }
  const tel = innerWidth <= 640,
    op = g.querySelector('details.sur')?.open;
  g.innerHTML =
    h +
    (!ov.length
      ? ''
      : tel && h
        ? `<details class="sur" ${op ? 'open' : ''}><summary>Ajouté par-dessus</summary>${ov.map(x => `<div class="ov">${x}</div>`).join('')}</details>`
        : h
          ? ov.map(x => `<div class="ov">${x}</div>`).join('')
          : ov.map((x, i) => (i ? `<div class="ov">${x}</div>` : x)).join(''));
  g.hidden = !g.innerHTML;
}
$('leg').addEventListener('change', e => {
  const t = e.target;
  if (t.dataset.rel) relShow[t.dataset.rel] = t.checked;
  if (t.name === 'am') A.mode = t.value;
  if (t.dataset.g) A.g[t.dataset.g] = +t.checked;
  if (t.dataset.md) A.m[t.dataset.md] = +t.checked;
  if (t.id === 'y0') A.y0 = Math.min(+t.value, A.y1);
  if (t.id === 'y1') A.y1 = Math.max(+t.value, A.y0);
  if (t.id === 'amin') A.min = +t.value;
  draw();
  if (t.id === 'cint') $('cint')?.focus();
});
$('leg').addEventListener('click', e => {
  const b = e.target.closest('[data-z]');
  if (b) map.setView(b.dataset.z.split(',').map(Number), 17);
});
