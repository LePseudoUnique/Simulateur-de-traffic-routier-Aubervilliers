/* Bruit du trafic : le calcul seul, sans affichage. Le même code sert à la page et aux contrôles (node).
   Émission : méthode européenne CNOSSOS-EU (arrêté du 23 décembre 2021). Propagation : facteurs de bruit/rues.json (geometrie.py). P = calcul/bruit_parametres.json.
   Aucun niveau n'est enregistré : tout part du trafic du modèle. Meilleur trafic, meilleur bruit. */
const BRUIT = {
  lg: x => 10 * Math.log10(x),
  borne: v => Math.min(130, Math.max(20, v)),
  /* puissance sonore d'un véhicule en dB(A) : c = famille (P.emission), v = vitesse en km/h */
  vehicule(P, c, v) {
    const e = P.emission[c], x = BRUIT.borne(v);
    return BRUIT.lg(
      P.ponderation_A.reduce((s, a, i) => {
        const roule = e.AR ? 10 ** ((e.AR[i] + e.BR[i] * Math.log10(x / 70)) / 10) : 0, moteur = 10 ** ((e.AP[i] + (e.BP[i] * (x - 70)) / 70) / 10);
        return s + (roule + moteur) * 10 ** (a / 10);
      }, 0),
    );
  },
  /* énergie par mètre de rue, pour un véhicule par heure */
  energie: (P, c, v) => 10 ** (BRUIT.vehicule(P, c, v) / 10) / (1000 * BRUIT.borne(v)),
  melange: (P, v) => Object.entries(P.composition).reduce((s, [c, x]) => s + x * BRUIT.energie(P, c, v), 0),
  /* rend une fonction (véhicules par jour, vitesse, bus [jour, soir, nuit]) -> puissance par mètre, moyenne sur 24 h, soir et nuit majorés (Lden) */
  source(P) {
    const m = new Map(), vu = (k, f) => m.get(k) ?? (m.set(k, f()), m.get(k)), maj = P.periodes.map(p => 10 ** (p.penalite / 10)), auto = P.periodes.reduce((s, p, i) => s + p.part * maj[i], 0);
    return (q, v, bus) => (q * auto * vu(v, () => BRUIT.melange(P, v)) + (bus ? bus.reduce((s, n, i) => s + n * maj[i], 0) * vu('b' + v, () => BRUIT.energie(P, P.bus.categorie, Math.min(v, P.bus.vitesse_max))) : 0)) / 24;
  },
  /* niveau devant les façades en dB : g = [[tronçon, facteur], ...] ; W = puissance de chaque tronçon */
  niveau(g, W) {
    const s = g.reduce((t, [j, f]) => t + f * (W[j] || 0), 0);
    return s > 1 ? BRUIT.lg(s) : 0;
  },
  /* tronçon ajouté depuis le dernier passage de geometrie.py : son seul trafic, à 10 m de l'axe */
  defaut: (P, i) => [[i, 1 / (2 * Math.hypot(P.propagation.sans_facade_m, P.propagation.hauteur_m))]],
  /* la carte officielle compte le retour du bruit sur la façade du bâtiment lui-même, pas le niveau utilisé pour les valeurs limites */
  retour: P => BRUIT.lg(2 - P.propagation.absorption_facade),
  classe: (P, x) => P.niveaux.reduce((k, n, i) => (x >= n.des ? i : k), 0),
  /* combien de fois les comptages dépassent le modèle hors grands axes, 1 au moins. L'écart se réduit tout seul avec de meilleurs comptages */
  manque(points, C) {
    const l = points.filter(p => p.cat >= 0 && !C[p.cat].struct && p.obs > 0 && p.mod > 0), s = k => l.reduce((t, p) => t + p[k], 0);
    return { k: l.length ? Math.max(1, s('obs') / s('mod')) : 1, n: l.length };
  },
};
if (typeof module !== 'undefined') module.exports = BRUIT;
