# v73 : une évolution du trafic s'affiche d'abord en %, le nombre de voitures en plus petit (demande de Léo). Appelé par ui73.py.
r("const flow=(i,ref)=>","""/* évolution d'une rue : en % si au moins 50 voitures par heure y passent aujourd'hui, sinon en voitures, car un % y serait trompeur */
const PEU=50,evo=(a,b)=>{const d=b-a;if(Math.abs(d)<.5||a>=PEU&&Math.abs(d/a)<.005)return{v:'0 %',s:'trafic inchangé',k:''};const n=Math.abs(d)<1.5?'1':nf(Math.round(Math.abs(d))),k=d<0?'dn':'up',u=+n>1||Math.abs(d)>=2;
 return a>=PEU?{v:sg(100*d/a,0)+' %',s:`de voitures, soit ${n} de ${d<0?'moins':'plus'} par heure`,k}:{v:sg(d,Math.abs(d)<10?1:0),s:`${u?'voitures':'voiture'} par heure. ${b>=PEU?'La rue est presque vide aujourd\\'hui':'La rue reste peu circulée'}, un pourcentage serait trompeur.`,k,peu:1}};
const flow=(i,ref)=>""")
r("""<div class="now"><b>${vh(q1)}</b><span>voitures par heure${changed()&&Math.abs(d)>.15?`, <strong class="${d<0?'dn':'up'}">${sg(d,Math.abs(d)<10?1:0)}</strong>`:''}</span></div>""",
"""${changed()?(x=>`<div class="now"><b class="${x.k}">${x.v}</b><span>${x.s}</span></div>`)(evo(q0,q1)):`<div class="now"><b>${vh(q1)}</b><span>voitures par heure</span></div>`}""")
r("<span>Aujourd'hui</span><i","<span>Aujourd'hui</span><i",1)
r("""${changed()?`<div class="bars">""","""${changed()?`<p class="meta" style="margin:0 0 4px">Voitures par heure</p><div class="bars">""")
r("""t+=`<br>${vh(flow(i,1))} → ${vh(flow(i))} véh/h`""","""{const a=flow(i,1),b=flow(i),x=evo(a,b);t+=x.peu?`<br>${vh(a)} → ${vh(b)} véh/h`:`<br><b>${x.v}</b> de trafic<br>${vh(a)} → ${vh(b)} véh/h`}""")
r("""<b class="${k}">${sg(x[1],Math.abs(x[1])<10?1:0)}</b></button>`""","""<span class="ev"><b class="${k}">${(z=>z.peu?z.v+' véh/h':z.v)(evo(flow(x[2],1),flow(x[2])))}</b><small>${vh(flow(x[2],1))} → ${vh(flow(x[2]))}</small></span></button>`""")
r("<h3>Où va le trafic (véh/h)</h3>","<h3>Où va le trafic</h3><p class=\"meta\" style=\"margin:0 0 4px\">Les plus gros écarts, avec les voitures par heure avant et après.</p>")
r("#leg{position:absolute;",".ev{text-align:right;flex:none}.ev small{display:block;color:var(--mute);font-size:13px;font-weight:400;font-variant-numeric:tabular-nums}\n#leg{position:absolute;")
