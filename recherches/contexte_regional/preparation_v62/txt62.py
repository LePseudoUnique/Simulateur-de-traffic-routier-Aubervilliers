r('Version 58 : Temps à trajets','''Version 62 : Contexte régional commune par commune (à partir de la v58, moteur des versions 58 à 61) :
  1. Demande voiture tous motifs entre 1 422 communes et Aubervilliers (`demande_communes_62.csv.gz`) : navettes INSEE + autres motifs,
     calés sur les volumes de l'enquête régionale EGT 2018-2020 (Paris, petite et grande couronne), + 18 % livraisons et VTC (hypothèse).
  2. Réseau élargi jusqu'à Roissy, l'A86 et l'A3 (`cache_reseau_aubervilliers_v6.pkl`, 750 brins régionaux).
  3. L'ajustement sur comptages ne peut plus que diviser ou multiplier un trajet par 2 (20 en v57) : les proportions entre communes tiennent.
  4. Voies rapides réactives : charge de fond figée sur S0, une voiture renvoyée sur l'A1 s'y ajoute et l'allonge.
  5. `SIM_NET.communes`, communes d'origine et de destination de chaque paire (champs 9 et 10 de `od`), `SIM_NET.od_communes`.

Version 58 : Temps à trajets''')
r("flux entre communes <b>INSEE navettes RP2023 (voiture)</b> et Roissy, ajustés sur","flux entre communes tous motifs : <b>INSEE navettes RP2023 (voiture)</b>, enquête régionale <b>EGT 2018-2020</b> et Roissy, ajustés sur")
r("<b>34,8 unités fixes tous motifs</b>","<b>48,4 unités fixes tous motifs</b>")
r("réparties en <b>29,8 %</b> <i>Sortants habitants</i>, <b>52,3 %</b> <i>Entrants actifs/usagers</i> et <b>17,8 %</b> <i>Internes proximité</i>","réparties en <b>42,2 %</b> <i>Sortants</i>, <b>42,2 %</b> <i>Entrants</i> et <b>15,6 %</b> <i>Internes proximité</i>")
r("part des flux voiture INSEE entre communes et de Roissy, puis chaque trajet qui passe sur une route comptée est corrigé pour se rapprocher","part des trajets en voiture de commune à commune (navettes INSEE, autres motifs calés sur l'enquête régionale, Roissy), puis chaque trajet qui passe sur une route comptée est corrigé, d'un facteur 2 au plus, pour se rapprocher")
r('''                "levée localement pour garantir 100 % de routabilité OD (I03). Désactivable via --sans-restrictions-virages."
            ),
        },
    ]
''','''                "levée localement pour garantir 100 % de routabilité OD (I03). Désactivable via --sans-restrictions-virages."
            ),
        },
        {
            "id_source": "SRC-27",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "v62 : trajets en voiture entre communes, tous motifs",
            "source_exacte": "INSEE, navettes domicile-travail RP2023 (voiture) ; OMNIL / Île-de-France Mobilités, résultats détaillés de l'EGT H2020 (enquête 2018-2020), page 17 : 13,9 millions de déplacements en voiture par jour, par couronne ; EGT 2010 pour les distances et 1,28 personne par voiture.",
            "valeurs_injectees": "10,7 millions de trajets de conducteurs par jour en Île-de-France, + 18 % livraisons et VTC. Autour d'Aubervilliers : 628 000 véh/j de transit candidat, 83 000 entrants et sortants, 15 400 internes.",
            "usage_modele": "Point de départ du transit, des entrants et des sortants. L'ajustement sur comptages reste entre 0,5 et 2 par trajet, pour ne pas déformer la part des communes.",
            "limite_et_verification": "Les motifs autres que le travail sont répartis par un modèle (population, taux de voiture, emplois, distance), non observés commune par commune. Les 18 % de livraisons et VTC sont une hypothèse. Sans aucun ajustement, la demande donne déjà environ les trois quarts des comptages réels.",
        },
        {
            "id_source": "SRC-28",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "v62 : bouchon de l'A1, de l'A86 et du périphérique",
            "source_exacte": "Réseau OpenStreetMap élargi jusqu'à Roissy ; charge des voies rapides : 92 % de la capacité en pointe, 72 % hors pointe, calée sur la vitesse moyenne du périphérique (35 km/h).",
            "valeurs_injectees": "Charge fixe par tronçon = charge totale - trafic simulé à l'état actuel.",
            "usage_modele": "Une voiture qui quitte la ville pour une voie rapide s'ajoute à son trafic, allonge son temps et peut en repousser d'autres vers la ville.",
            "limite_et_verification": "Les autres automobilistes de l'A1 ne changent pas d'itinéraire. Aucune mesure du trafic GPS réel.",
        },
    ]
''')
r('''        return ajuster_od_sur_comptages(p_c, cibles, u0, _run, PEAK_DEMAND_FACTOR * demand_scale_h)''','''        # v62 : l'ajustement porte aussi sur des trajets restés sur les voies rapides, déjà compris dans la charge de fond figée ;
        # il se fait donc toujours avec la charge totale (maximum des deux), la charge figée reprend juste après
        f_s = FOND_SOMME
        globals()["FOND_SOMME"] = False
        try:
            return ajuster_od_sur_comptages(p_c, cibles, u0, _run, PEAK_DEMAND_FACTOR * demand_scale_h)
        finally:
            globals()["FOND_SOMME"] = f_s''')
r('''        pair = frozenset((u, v))
        if pair in pairs_meta:
            continue
        geom = row.geometry''','''        pair = frozenset((u, v))
        if pair in pairs_meta or row.get("regionale") is True:   # v62 : axes régionaux ajoutés, hors catalogue des rues
            continue
        geom = row.geometry''')
r('              runSingleSourceDijkstraTurnAug(grp.o, activeWeight);','''              /* v62 : arrêt dès que toutes les destinations sont atteintes (résultat identique, calcul plus court) */
              stopId62++; stopN62 = 0;
              for (var dm = 0; dm < grp.items.length; dm++) {
                var sm = destStateAug[grp.items[dm].d];
                if (stopMark62[sm] !== stopId62) { stopMark62[sm] = stopId62; stopN62++; }
              }
              runSingleSourceDijkstraTurnAug(grp.o, activeWeight);''')
r('          if (dU > distAug[u]) continue;\n','          if (dU > distAug[u]) continue;\n          if (stopMark62[u] === stopId62 && --stopN62 === 0) break;\n')
r('            distAug = new Float64Array(nAugStates);\n','            distAug = new Float64Array(nAugStates);\n            stopMark62 = new Int32Array(nAugStates);\n')
r('      var distAug = null, ','      var stopMark62 = null, stopId62 = 0, stopN62 = 0;\n      var distAug = null, ')
