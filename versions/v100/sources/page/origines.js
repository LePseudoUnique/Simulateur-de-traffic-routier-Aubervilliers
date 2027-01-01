/* ---------- origine des voitures (v63) ---------- */
const CM = D.sim.communes,
  OR = CM && D.sim.origines,
  OT = OR
    ? OR.communes
        .map(x => ({ ...x, ...CM[x.c], tot: x.entrant + x.sortant + x.transit_depart + x.transit_arrivee, tr: x.transit_depart + x.transit_arrivee }))
        .sort((a, b) => b.tot - a.tot)
    : [];
const AUB = [48.9135, 2.3845],
  MOM = OT[0]?.tot || 1;
const oHome = () => {
  map.stop();
  const t = OT.slice(0, 14).map(x => [x.lat, x.lon]);
  map.fitBounds(L.latLngBounds([...t, AUB]), {
    paddingTopLeft: [innerWidth > 900 ? 280 : 12, 70],
    paddingBottomRight: [24, innerWidth > 640 ? 30 : 190],
    animate: false,
  });
};
function oDraw() {
  OT.slice(0, 14)
    .reverse()
    .forEach(x => {
      const w = Math.max(1.2, 16 * Math.sqrt(x.tot / MOM));
      L.polyline([[x.lat, x.lon], AUB], { renderer: rData, color: col('--link'), weight: w, opacity: 0.45, lineCap: 'round' })
        .bindTooltip(oTip(x), { sticky: true })
        .addTo(dat);
    });
  OT.slice(0, 14).forEach(x => mark([x.lat, x.lon], relI(x.fiab, 18), 18, oTip(x)));
}
const oTip = x =>
  `<b>${esc(x.nom)}</b><br>${oR(x.entrant + x.sortant)} voitures par jour depuis ou vers Aubervilliers<br>${oR(x.tr)} qui traversent la ville<br>${REL[x.fiab][1]}`;
const oLeg = () =>
  `<h2>D'où viennent les voitures</h2><div class="orig">${OT.slice(0, innerWidth > 640 ? 8 : 4)
    .map(x => `<div>${relI(x.fiab, 14)}<span>${esc(x.nom)}</span><i style="width:${Math.max(3, (56 * x.tot) / MOM)}px"></i><b>${oR(x.tot)}</b></div>`)
    .join(
      '',
    )}</div><p>Voitures par jour qui partent de la commune ou y vont, et qui passent par Aubervilliers. Estimation, sans comptage par commune.</p>`;
const oCard = i => {
  const z = OR && D.sim.origines_rues?.[i];
  return z
    ? `<h3>D'où viennent ces voitures</h3><div class="orig">${z.top
        .filter(x => x[1] >= 1)
        .map(([c, p]) => `<div><span>${esc(CM[c].nom)}</span><i style="width:${Math.max(3, 1.1 * p)}px"></i><b>${nf(p)} %</b></div>`)
        .join('')}</div><p class="meta">Commune de départ, avant tout changement. ${relI('ko', 13)} Simple estimation.</p>`
    : '';
};
const oR = v => nf(v < 1000 ? Math.round(v / 10) * 10 : Math.round(v / 100) * 100);
const oPane = () => {
  const s = OR.source,
    g = {},
    T = OT.filter(x => x.code !== '93001');
  T.forEach(x => {
    const v = g[x.groupe] || (g[x.groupe] = [0, 0]);
    v[0] += x.entrant + x.sortant;
    v[1] += x.tr;
  });
  const H = th('Commune', 'Depuis ou vers la ville', 'Traversent la ville', 'Part du transit'),
    row = x =>
      tr(
        `<span style="display:inline-flex;gap:7px">${relI(x.fiab)}<span>${esc(x.nom.replace(' Arrondissement', ''))}</span></span>`,
        oR(x.entrant + x.sortant),
        oR(x.tr),
        nf(x.part_transit) + ' % ± ' + nf(x.part_transit_et, x.part_transit_et < 1 ? 1 : 0),
      );
  return (
    h2t("D'où viennent les voitures", `Environ ${nf(Math.round(s.traversants_jour / 1000) * 1000)} traversent la ville chaque jour`) + `<p>Environ ${nf(Math.round(s.traversants_jour / 1000) * 1000)} voitures par jour (± ${oR(s.traversants_et)}) traversent Aubervilliers sans s'y arrêter. « Part du transit » dit combien de ces trajets partent de la commune ou y arrivent. Un trajet a deux bouts : le total dépasse 100 %.</p><p>${relI('mid', 14)} Estimation sur sources solides. ${relI('ko', 14)} Simple estimation. Aucune commune n'est comptée directement et, sous 2 %, l'ordre n'est pas sûr.</p>` +
    tb(H, T.slice(0, 25).map(row)) +
    `<details class="src"><summary>Les communes suivantes</summary>${tb(H, T.slice(25, 100).map(row))}</details><h2>Par territoire</h2>` +
    tb(
      th('Territoire', 'Depuis ou vers la ville', 'Traversent la ville'),
      Object.entries(g)
        .sort((a, b) => b[1][0] + b[1][1] - a[1][0] - a[1][1])
        .map(([k, v]) => tr(esc(k), oR(v[0]), oR(v[1]))),
    ) +
    `<p>Voitures par jour, tous motifs. Un trajet qui traverse la ville est compté à son départ et à son arrivée. Sources : ${esc(s.texte)}. Données ${esc(s.annee)}, ${nf(s.tirages)} tirages.</p>`
  );
};
