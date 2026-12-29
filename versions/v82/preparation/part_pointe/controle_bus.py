"""Contrôle de la journée par les horaires de bus (v80). usage : controle_bus.py dossier_version dossier_niveaux [sortie.csv]
Même calcul que scripts/valide_bus.py pour le profil retenu : retard du modèle à chaque heure, moins celui du niveau le plus bas."""
import json,sys,csv,math,statistics as st
V,N=sys.argv[1:3];J=V+'/calcul/journee/';E=json.load(open(V+'/sources/donnees_page.json'))['sim']['edges'];B=json.load(open(J+'bus_lignes.json'));OBS={o['g']:o for o in json.load(open(V+'/preparation/files_attente_v69/obs.json'))}
R=[json.load(open(f'{N}/n_{t}.json')) for t in range(4)];K={float(k):k for k in R[0]};KS=sorted(K);TT={k:[st.mean(r[K[k]]['tt'][i] for r in R) for i in range(len(R[0][K[k]]['tt']))] for k in KS}
t=lambda g,k:sum(min(1,m/E[int(i)][4])*(TT[k][int(i)] if TT[k][int(i)]<9000 else E[int(i)][4]/8.3) for i,m in OBS[g]['brins'].items())
def interp(g,k):
    j=max(1,next(i for i,x in enumerate(KS) if x>=k));a,b=KS[j-1],KS[j];return t(g,a)+(t(g,b)-t(g,a))*(k-a)/(b-a)
P=[(int(r['heure']),float(r['niveau'])) for r in csv.DictReader(open(V+'/calcul/profil_journee.csv',encoding='utf-8-sig'),delimiter=';')]
H=range(6,22);G=[g for g in B if all(B[g]['t'][str(h)] for h in H)];m=sum(OBS[g]['m'] for g in G)/1000;dc=5*sum(OBS[g]['arrets'] for g in G)/m
bus=[max(0,sum(B[g]['t'][str(h)]-min(x for x in B[g]['t'].values() if x) for g in G)/m-(dc if 7<=h<20 else 0)) for h in H];mod=[sum(interp(g,k)-t(g,KS[0]) for g in G)/m for _,k in P]
def cor(a,b):
    p,q=st.mean(a),st.mean(b);return sum((x-p)*(y-q) for x,y in zip(a,b))/math.sqrt(sum((x-p)**2 for x in a)*sum((y-q)**2 for y in b))
l=sorted(cor([interp(g,k) for _,k in P],[B[g]['t'][str(h)] for h in H]) for g in G)
print(len(G),'sens, corrélation',round(cor(bus,mod),2),'écart moyen',round(st.mean(abs(a-b) for a,b in zip(bus,mod)),1),'s/km ; ligne par ligne, médiane',round(st.median(l),2));print(' '.join(f'{x:.0f}' for x in bus));print(' '.join(f'{x:.0f}' for x in mod))
if len(sys.argv)>3: open(sys.argv[3],'w',encoding='utf-8-sig').write('heure;niveau;bus_s_par_km;modele_s_par_km\n'+''.join(f'{h};{k};{b:.1f};{x:.1f}\n' for (h,k),b,x in zip(P,bus,mod)))
