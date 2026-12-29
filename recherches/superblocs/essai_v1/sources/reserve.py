# réserve de capacité, méthode des débits critiques : 1 - Y/(1-L/C). Une file par entrée (prudent), débits Systra.
C=80;L=10
J={
"Victor Hugo / Félix Faure (pont de Stains)":dict(ns=((540,370),(400,410)),eo=((350,660),)),
"Landy / quais du canal (pont du Landy), entrée ouest non comptée":dict(ns=((680,540),(140,450)),eo=((510,180),)),
"Crèvecœur / Pasteur / Anatole France":dict(ns=((520,560),(140,190)),eo=((510,480),(150,310))),
"Casanova / Tillon":dict(ns=((310,340),),eo=((260,200),(280,370))),
"Mairie, avant travaux":dict(ns=((400,240),(140,210)),eo=((400,350),(290,350))),
"Quatre-Chemins (deux entrées non comptées)":dict(ns=((510,660),),eo=((350,200),(170,150))),
}
print("carrefour;moment;debit_critique;reserve_1200;reserve_1400;reserve_1600;places_en_plus_1400")
for k,v in J.items():
    for m,i in (("matin",0),("soir",1)):
        q=max(a[i] for a in v['ns'])+max(a[i] for a in v['eo']);g=1-L/C
        r=[1-q/s/g for s in (1200,1400,1600)]
        print(k,m,q,*[f"{x*100:.0f}%" for x in r],round(1400*g-q),sep=';')
