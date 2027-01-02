/* Temps entre deux arrêts, lus dans les départs annoncés à chacun.
   Le numéro de course de la RATP ne suit pas un vrai bus : on associe donc chaque départ au premier départ plausible de l'arrêt suivant (même règle que collecteur_bus_v1, entre 4 km/h plus une minute et 50 km/h). */
export function tempsEntreArrets(j, paires, t, arrets) {
  const S = new Map();
  let pass = 0;
  for (const d of j?.Siri?.ServiceDelivery?.EstimatedTimetableDelivery || [])
    for (const f of d.EstimatedJourneyVersionFrame || [])
      for (const v of f.EstimatedVehicleJourney || [])
        for (const c of [].concat(v.EstimatedCalls?.EstimatedCall || v.EstimatedCalls || [])) {
          const h = Date.parse(c.ExpectedDepartureTime || c.ExpectedArrivalTime || ''),
            q = c.StopPointRef?.value?.split(':')[3];
          if (!q || !(h >= t - 60000 && h <= t + 36e5)) continue;
          pass++;
          S.has(q) ? S.get(q).push(h) : S.set(q, [h]);
        }
  for (const l of S.values()) l.sort((a, b) => a - b);
  const p = {};
  for (const [x, y, m] of paires || []) {
    const lo = (m / 50) * 3600,
      hi = (m / 4) * 3600 + 60000,
      o = [],
      Y = S.get(y) || [];
    let k = 0;
    for (const a of S.get(x) || []) {
      while (k < Y.length && Y[k] < a + lo) k++;
      if (k < Y.length && Y[k] <= a + hi) o.push(Y[k++] - a);
    }
    if (o.length) p[x + '-' + y] = [Math.round(o.reduce((a, b) => a + b) / o.length / 1000), o.length];
  }
  /* départs annoncés aux arrêts suivis, en secondes après la lecture : de quoi retrouver plus tard le dernier temps prévu avant chaque passage */
  const u = new Set((arrets || []).concat(...(paires || []).map(q => [q[0], q[1]]))),
    d = [...S].filter(([q]) => u.has(q)).map(([q, l]) => q + ':' + l.map(h => Math.round((h - t) / 1000)).join(',')).join(' ');
  return { pass, p, d };
}
