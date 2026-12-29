x=open('/mnt/project-files/scenarios_dynamiques/essai_v1/sources/extraction_tirages.py',encoding='utf8').read()
s=open('w/etude_circulation_aubervilliers_62.py',encoding='utf8').read()
a=x[x.index("a='")+3:x.index("\\n'\nassert")]+'\n';ins=x[x.index("ins='''")+7:x.index("'''\ns=s.replace")]
def r(q,w):
    global ins
    assert ins.count(q)==1,q;ins=ins.replace(q,w)
r('SEEDS"].startswith("1,")','SEEDS"].startswith("0")')
r('        p_i = build_pairs(','        if rep_i == 0:\n            p_i = pairs_by_cat\n            aff_l15_i, aff_rep_i, pend_i, u_i = pair_l15_aff, pair_rep_aff, pair_pend_cos, TRANSIT_EQUIV_UNITS\n            FLUX_FAM_COUPLE.clear(); FLUX_FAM_COUPLE.update(FAM_MAIN62[0]); ECHANGE_COM62.update(FAM_MAIN62[1])\n        else:\n            p_i = build_pairs(')
i=ins.index("        aff_l15_i = compute");j=ins.index("        dist_i =")
ins=ins[:i]+''.join('    '+l+'\n' for l in ins[i:j].rstrip('\n').split('\n'))+ins[j:]
r('        dist_i =','        com_i = com62_paires(p_i)\n        com_l, com_ix = liste_communes62()\n        bil = bilan62(G0, G_full, p_i, com_i, dict(peak_hour=True, G_route=G_full, inside_nodes=inside, modal_shift_by_cat={}, hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h, iters_override=BPR_ITERS, pair_l15_aff=aff_l15_i, pair_rep_aff=aff_rep_i, pair_pend_cos=pend_i, rep_info=rep_info, period_mode="peak"), u_i)\n        dist_i =')
ins=ins.replace('u_main_v57 = TRANSIT_EQUIV_UNITS\n','u_main_v57 = TRANSIT_EQUIV_UNITS\n') 
r('j < len(_g) else 0)]','j < len(_g) else 0), *champs_com62(com_i[c_n][j], com_ix)]')
r('"od": _od}','"od": _od, "od_communes": {c_n: {str(j): [[com_ix[o], com_ix[d_], sh] for o, d_, sh in z] for j, z in enumerate(zz) if len(z) > 1} for c_n, zz in com_i.items()}, "bilan": bil}')
r('        TRANSIT_EQUIV_UNITS = u_main_v57\n','        if rep_i:\n            TRANSIT_EQUIV_UNITS = u_main_v57\n')
assert s.count(a)==1
s=s.replace(a,ins+a).replace('import argparse\n','import argparse, time as _tx\n_t0x = _tx.time()\n',1)
s=s.replace('for axe in sorted({cb["axe"] for cb in cibles_v57 if not cb["systra"]}):','for axe in []:')
open('w/x62.py','w',encoding='utf8').write(s)
