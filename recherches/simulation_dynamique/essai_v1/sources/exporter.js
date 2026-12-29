// Rassemble les résultats des deux outils pour la page et les tableaux.
const fs=require('fs'),D=require('./moteur_dynamique.js'),mean=v=>{v=v.filter(x=>x!=null);return v.length?v.reduce((a,x)=>a+x,0)/v.length:null};
const CAS=[['soir','soir','','Soir, réglage de départ','sumo'],['matin','matin','','Matin, réglage de départ','sumo'],['v71','v71','','Trafic de la v71','sumo'],['vert6','soir','vert6','Soir, feu vert de 6 s','sumo'],['sadi150','soir','sadi150','Soir, 1,5 fois plus de voitures rue Sadi Carnot','sumo'],['cycle120','soir','cycle120','Soir, cycle de 120 s','sumo'],['aval50','soir','aval50','Soir, avenue Victor Hugo bouchée plus au sud','sumo_aval50'],['aval75','soir','aval75','Soir, avenue Victor Hugo ralentie plus au sud','sumo_aval75']];
const B=[...Array(48)].map((_,k)=>k+6),W=[...Array(12)].map((_,k)=>27+k),OUT={cas:{}},T=[],R=[];let Z0;
for(const[id,c,v,titre,dos]of CAS){const Z=JSON.parse(fs.readFileSync(v?`zone_${v}.json`:'zone.json'));Z0=Z0||Z;const r=D.moyenne(Z,c,{profil:D.profil(Z.creux)},8),S=fs.readdirSync(dos).filter(f=>RegExp('^'+c+(v?'_'+v:'')+'_\\d+\\.json$').test(f)).map(f=>JSON.parse(fs.readFileSync(dos+'/'+f)));
 const o={titre,sumo_n:S.length,rues:{}};let X=[],Y=[];
 for(const a of Z.aretes){const n=r.rues[a.i],m=k=>B.map(b=>mean(S.map(s=>s.rues[a.i][k][b])));const sf=m('file'),sd=m('duree'),so=m('sorties'),mn=B.map(b=>Math.min(...S.map(s=>s.rues[a.i].file[b]))),mxx=B.map(b=>Math.max(...S.map(s=>s.rues[a.i].file[b])));
  const nf=B.map(b=>n.file[b]),nd=B.map(b=>n.duree[b]),ns=B.map(b=>n.sorties[b]);X.push(...nf);Y.push(...sf);const ro=x=>x.map(y=>y==null?null:Math.round(y));
  o.rues[a.i]={nf:ro(nf),sf:ro(sf),nd:ro(nd),sd:ro(sd),...(a.i===3084?{nr:B.map(b=>n.rouges[b]),smin:ro(mn),smax:ro(mxx)}:{})};
  B.forEach((b,k)=>{const h=15.5+b/12;T.push([id,`${Math.floor(h+1e-9)}:${String(Math.round((h%1)*60)%60).padStart(2,'0')}`,a.i,a.nom,a.u,a.v,Math.round(a.long),...[nf[k],sf[k],nd[k],sd[k],ns[k],so[k]].map(x=>x==null?'':Math.round(x))].join(';'))})}
 const mx=mean(X),my=mean(Y),co=X.reduce((s,x,k)=>s+(x-mx)*(Y[k]-my),0)/Math.sqrt(X.reduce((s,x)=>s+(x-mx)**2,0)*Y.reduce((s,y)=>s+(y-my)**2,0));
 const M=(i,k,j)=>mean(W.map(b=>j?mean(S.map(s=>s.rues[i][k][b])):r.rues[i][k][b])),f=x=>x==null?'':x.toFixed(0);
 o.lien=+co.toFixed(2);o.ecart=+mean(X.map((x,k)=>Math.abs(x-Y[k]))).toFixed(1);o.sadi={rouges:+M(3084,'rouges').toFixed(1),duree:Math.round(M(3084,'duree')),sduree:Math.round(M(3084,'duree',1)),file:Math.round(M(3084,'file')),sfile:Math.round(M(3084,'file',1))};
 R.push([id,titre,S.length,o.lien,o.ecart,...[3084,944,1704,1903].flatMap(i=>[M(i,'file'),M(i,'file',1),M(i,'duree'),M(i,'duree',1),M(i,'sorties'),M(i,'sorties',1)].map(f)),o.sadi.rouges].join(';'));OUT.cas[id]=o;console.log(id,S.length,'lien',o.lien,'écart',o.ecart,JSON.stringify(o.sadi))}
OUT.aretes=Z0.aretes.map(a=>({i:a.i,n:a.nom,u:Z0.xy[a.uo],v:Z0.xy[a.vo],l:Math.round(a.long),q:a.q}));OUT.feux=Z0.feux;
fs.writeFileSync('page.json',JSON.stringify(OUT));
fs.writeFileSync('files_par_tranche.csv','\ufeffcas;heure;troncon;rue;de;vers;longueur_m;file_m_essai;file_m_sumo;duree_s_essai;duree_s_sumo;sorties_veh_h_essai;sorties_veh_h_sumo\n'+T.join('\n')+'\n');
const H=['sadi_carnot','felix_faure_vers_NO','victor_hugo_vers_S','pont_de_stains_vers_NE'].flatMap(n=>['file_m','file_m_sumo','duree_s','duree_s_sumo','sorties_veh_h','sorties_veh_h_sumo'].map(k=>n+'_'+k));
fs.writeFileSync('comparaison_sumo.csv','\ufeffcas;description;passages_sumo;correlation_files;ecart_moyen_m;'+H.join(';')+';sadi_carnot_feux_rouges\n'+R.join('\n')+'\n');
