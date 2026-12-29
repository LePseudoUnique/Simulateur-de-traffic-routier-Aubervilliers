"""Interface v73 : ouverture sur les sens uniques, bouton « Actualiser », calques à cumuler, bouchons, auteur. usage : ui73.py ui_v69.html calques.js sortie.html"""
import re,sys
s=open(sys.argv[1],encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r('version 69</title>','version 73</title>')
# --- auteur
r('<div class="top"><h1>Circuler à Aubervilliers</h1>','<div class="top"><h1>Circuler à Aubervilliers<span class="by">Outil réalisé par Léo Hardi-Bost</span></h1>')
# --- style
r('#leg{position:absolute;',""".by{font-weight:400;margin-inline-start:12px;opacity:.85}
#lens .dd{background:var(--ink);color:var(--paper)}#lens .dd:hover{background:var(--ink)}#lens .dd span{font-weight:400}#lens .dd::after{content:"";display:inline-block;width:.42em;height:.42em;border:solid;border-width:0 2px 2px 0;transform:translateY(-.2em) rotate(45deg);margin-inline-start:.5em}
#lens .sep{flex:none;align-self:center;color:var(--mute);font-size:14px;padding:2px 2px 0 10px}
#lens [data-s]::before{content:"";display:inline-block;width:14px;height:14px;margin-inline-end:7px;vertical-align:-2px;border:2px solid var(--mute);border-radius:4px}
#lens [data-s][aria-pressed=true]{background:var(--soft);color:var(--ink)}#lens [data-s][aria-pressed=true]::before{background:var(--link);border-color:var(--link);box-shadow:inset 0 0 0 2px var(--paper)}#lens [aria-disabled=true]{opacity:.45}
#pop{position:absolute;top:64px;left:12px;z-index:1100;width:min(380px,calc(100vw - 24px));max-height:calc(100% - 76px);overflow:auto;background:var(--paper);border-radius:8px;box-shadow:0 12px 40px #0005;padding:8px}#pop p{margin:8px 10px 2px;color:var(--mute);font-size:14.5px}#pop .pick{margin:6px 10px 10px}#pop .opt{padding:7px 10px}
#leg .ov{border-top:1px solid var(--line);margin-top:9px;padding-top:9px}
#leg{position:absolute;""")
r("--ok:light-dark(#1a8a3c","--b1:light-dark(#e8a02c,#9a6410);--b2:light-dark(#d4501c,#ee7035);--b3:light-dark(#7d0f1e,#ffc2ae);\n--ok:light-dark(#1a8a3c")
r("@media(max-width:640px){.top{font-size:14px}","@media(max-width:640px){.by{display:block;margin:0;font-size:13px}#lens .sep{display:none}.top{font-size:14px}")
r('<section id="leg"','<div id="pop" hidden></div>\n <section id="leg"')
r('aria-label="Ce que montre la carte"','aria-label="Calques de la carte"')
# --- calques
a=s.index("const LENS=[['delta'");b=s.index("const sw=(c,h,n)=>");s=s[:a]+open(sys.argv[2],encoding='utf8').read()+s[b:]
r("sc:2,eq:false","sc:1,eq:false");r("lens:'delta',rules:[]","lens:'delta',sur:{amen:true},rules:[]")
r("if(S.lens==='amen'||S.lens==='trafic')S.lens='delta'","if(S.lens==='fond'||S.lens==='trafic')S.lens='delta'")
r(" if(l==='com'&&B)drawCom();"," if(l==='com'&&B)drawCom();\n if(l==='bou'&&B)drawBou();")
r(" if(l==='mailles')D.sb"," if(on('mailles'))D.sb");r(" if(l==='acc'){const z=zones();if(A.mode"," if(on('acc')){const z=zones();if(A.mode")
r(" if(l==='fiab'||l==='portes'){if(l==='portes')D.glin"," if(on('shop'))K.commerces.forEach(c=>L.circleMarker([c[0],c[1]],{renderer:rData,interactive:false,radius:3.4,color:col('--paper'),weight:1,fillColor:col('--ink'),fillOpacity:.85}).addTo(dat));\n if(on('portes')){if(l==='fond')D.glin")
r(" D.gpt.forEach(g=>{if(!relShow"," D.gpt.forEach(g=>{if(!relShow")
r("  if(l==='fiab'){D.cntl.forEach(x=>{if(relShow[x.f])","  }\n if(on('fiab')){{if(l==='fond')D.cntl.forEach(x=>{if(relShow[x.f])")
r(" if(l==='amen')signs();if(l==='trafic'||l==='delta'||l==='com')signs(true);"," if(on('amen')&&l!=='hab')signs(l!=='fond');")
r("if(!['trafic','delta','amen','enjeu','com'].includes(S.lens)","if(!['trafic','delta','bou','fond','enjeu','com'].includes(S.lens)")
r("if(S.lens==='enjeu')t+=","if(B&&S.lens==='bou')t+=bouTip(i);if(S.lens==='enjeu')t+=")
# --- légende : la couleur d'abord, puis ce qui est ajouté
r(" if(l==='amen'){const k=[];"," if(l==='bou')h=B?bouLeg():'';if(l==='fond')h='';\n const ov=[];if(on('amen')&&l!=='hab'){const k=[];")
r("  h='<h2>Ce qui change sur place</h2>'+(k.map(","  if(k.length||l==='fond')ov.push('<h2>Aménagements</h2>'+(k.map(")
r("Choisissez un aménagement dans la phrase, ou cliquez une rue.</p>')}\n if(l==='orig')h=oLeg();","Choisissez un aménagement dans la phrase, ou cliquez une rue.</p>'))}\n if(l==='orig')h=oLeg();")
r(" if(l==='mailles')h=`"," if(on('mailles'))ov.push(`");r("de 13 à 33 hectares par quartier.</p>`;","de 13 à 33 hectares par quartier.</p>`);\n if(on('shop'))ov.push(`<h2>${K.commerces.length} commerces repérés</h2><p style=\"display:block\">Boutiques, restaurants et services employeurs, base Sirene de décembre 2026.</p>`);")
r(" if(l==='fiab'){const n={ok:0,mid:0,ko:0};[...CG.map(g=>g[0]),...D.gpt].forEach(x=>n[x.f]++);h='<h2>D\\'où viennent les chiffres ?</h2>'"," if(on('fiab')||on('portes')){const n={ok:0,mid:0,ko:0};[...(on('fiab')?CG.map(g=>g[0]):[]),...(on('portes')?D.gpt:[])].forEach(x=>n[x.f]++);ov.push('<h2>'+[on('fiab')&&'Comptages',on('portes')&&'Entrées de ville'].filter(Boolean).join(' et ').replace('et E','et e')+'</h2>'")
r("+'<p>Comptages et entrées de ville. Une entrée prend la couleur de son sens le moins fiable.</p>'}","+(on('portes')?'<p>Une entrée prend la couleur de son sens le moins fiable.</p>':''))}")
r(" if(l==='portes'){const t=D.gates.slice(0,8);h=`<h2>Entrées et sorties de la ville</h2><p"," if(on('portes')){const t=D.gates.slice(0,8);ov.push(`<p")
r("</tr>`).join('')}</table></div></details>`}\n if(l==='acc')","</tr>`).join('')}</table></div></details>`)}\n if(l==='acc')")
r(" if(l==='acc'){const z=zones(),sel"," if(on('acc')){const z=zones(),sel");r("const was=g.querySelector('details')?.open&&g.dataset.l==='acc';\n  h=`","const was=g.querySelector('details.ac')?.open;\n  ov.push(`")
r("""+'</ol>':''}<details ${was?'open':''}><summary>Affiner""","""+'</ol>':''}<details class="ac" ${was?'open':''}><summary>Affiner""")
r("""${esc(t)}</label>`).join('')}</details>`}\n g.innerHTML=h;g.dataset.l=l}""","""${esc(t)}</label>`).join('')}</details>`)}
 const tel=innerWidth<=640,op=g.querySelector('details.sur')?.open;g.innerHTML=h+(!ov.length?'':tel&&h?`<details class="sur" ${op?'open':''}><summary>Ajouté par-dessus</summary>${ov.map(x=>`<div class="ov">${x}</div>`).join('')}</details>`:h?ov.map(x=>`<div class="ov">${x}</div>`).join(''):ov.map((x,i)=>i?`<div class="ov">${x}</div>`:x).join(''));g.hidden=!g.innerHTML}""")
r("${S.lens==='com'?comCard(i):''}${oCard(i)}","${S.lens==='com'?comCard(i):''}${B?bouCard(i):''}${oCard(i)}")
# --- sens uniques : même dessin pour le plan d'ouverture et le plan actualisé (e = brin fermé, ~e = brin ouvert)
r(" if(recal())S.plan.brins.forEach(e=>{const g=E0[e]"," if(S.sc===1)(recal()?S.plan.brins:PUB).filter(e=>e>=0).forEach(e=>{const g=E0[e]")
r("'Sens unique du plan recalculé, '+esc(nomB(e)))});","(INV(e)?'Sens unique inversé, ':'Sens unique, ')+esc(nomB(e))+'<br>Les vélos gardent le double sens')});")
a=s.index(" else if(S.sc===1){const seen={}");b=s.index("\n",a);s=s[:a]+s[b+1:]
r("const PUB=E0.map((e,i)=>(e[2]&1)&&!(e[2]&2)?i:-1).filter(i=>i>=0);","")
r("/* ---------- état ---------- */","/* ---------- état ---------- */\n/* plan de sens uniques publié : e = brin fermé, ~e = brin virtuel ouvert (rue déjà à sens unique, inversée) */\nconst E0=D.sim.edges,PUB=E0.flatMap((e,i)=>(e[2]&1)&&!(e[2]&2)?[i]:!(e[2]&1)&&(e[2]&2)?[~i]:[]),OUVR=new Set(E0.flatMap(e=>e[2]&1?[e[0]+'_'+e[1]]:[])),INV=e=>!OUVR.has(E0[e][1]+'_'+E0[e][0]);")
r("const E0=D.sim.edges,nomB=","const nomB=")
r("const parRue=b=>{const o={};b.forEach(","const parRue=b=>{const o={};b.filter(e=>e>=0).forEach(")
r("nO=new Set(D.mod[1].filter(x=>x.op&&x.nom).map(x=>x.nom)).size;","rueB=b=>new Set(b.filter(e=>e>=0).map(e=>D.sim.names[E0[e][14]])).size,nO=rueB(PUB);")
# --- textes et lisibilité des sens uniques
r("mark(m,sign('oneway',s,null)","const q=map.latLngToContainerPoint(m);if(vus.some(o=>Math.hypot(o.x-q.x,o.y-q.y)<s*1.15))return;vus.push(q);mark(m,sign('oneway',s,null)")
r("function signs(small){const s=small?20:26;","function signs(small){const s=small?(map.getZoom()<15?15:20):26,vus=[];")
r("map.on('zoomend',()=>{if(S.lens==='hab')draw()});","map.on('zoomend',()=>{if(S.lens==='hab'||S.sc===1&&S.sur.amen)draw()});")
r("'on mettait des rues en sens unique','Rues en sens unique',nO+' rues passent en sens unique pour gêner le transit. Les vélos gardent le double sens.'","'on changeait des sens uniques','Sens uniques optimisés',`${nO} rues locales passent en sens unique ou changent de sens, pour gêner le transit. Aucune adresse ni aucun parking connu n'est coupé. Pas de rue de bus. Les vélos gardent le double sens.`")
r("Vélos, piétons, bus et secours passent. ${nD} rues","Vélos, piétons, bus et secours passent. Accès aux parkings à vérifier sur place. ${nD} rues")
r("['csv')csv()};","['csv')csv()};",0)
r("function undo(){","function propre(){if(!S.rules.length&&!S.rep&&!S.l15)S.plan=null}\nfunction undo(){")
r("function upd(){ask();","function upd(){propre();ask();")
# --- bouton « Actualiser » : le plan de sens uniques s'adapte aux rues modifiées
r('<script type="text/plain" id="engine">/*ENGINE*/</script>','<script type="text/plain" id="engine">/*ENGINE*/</script>\n<script type="text/plain" id="optim">/*OPTIM*/</script>')
a=s.index("/* Le recalcul tourne dans plusieurs fils à part");b=s.index("function planPane()");s=s[:a]+open(sys.argv[5],encoding='utf8').read()+s[b:]
a=s.index(" if(S.sc===1){if(RC)h.push(");b=s.index(" $('al').innerHTML=h.map");s=s[:a]+''' if(S.sc===1){const vieux=S.plan?S.plan.sig!==sig():S.rules.length||S.rep||S.l15;
  if(RC)h.push(`<div class="av" aria-live="off"><b>Actualisation</b><b class="avp">${Math.floor(RC.p*100)} %</b><progress max="1" value="${RC.p}" aria-label="Avancement de l'actualisation"></progress><span class="avt">${RC.t}</span><span class="avr">${resteTxt()}</span></div>`+bt('stop','Arrêter'));
  else if(RCE)h.push(`<span>L'actualisation a échoué : ${esc(RCE)}</span>`+bt('calc','Réessayer','go2'));
  else if(vieux)h.push(`<span><b>Le plan de sens uniques n'est plus à jour.</b> Il ne tient pas compte de ${S.rules.length?(S.plan?'vos dernières modifications':'vos modifications'):'ce projet'}.</span>`+bt('calc','Actualiser','go2')+(S.plan?bt('pub','Revenir au plan de départ'):''));
  else if(S.plan)h.push(`<span><b>Plan à jour.</b> ${S.plan.garde?'Le plan de départ reste le meilleur trouvé.':`${{mieux:'Mieux que le plan de départ',pire:'Pas mieux que le plan de départ',part:'Moins de transit, mais trajets plus longs',egal:'Pas nettement mieux que le plan de départ'}[avis(S.plan.cmp)[0]]} : transit de quartier ${pct(S.plan.cmp.q[0])} ± ${nf(S.plan.cmp.q[1],1)}, sur ${S.plan.cmp.n} tirages.`} Les chiffres du bas viennent d'un seul tirage.</span>${S.plan.garde?'':bt('voir','Voir les rues')+bt('pub','Revenir au plan de départ')}`)}
'''+s[b:]
r("' (plan recalculé)'","' (plan actualisé)'");r("['plan','Plan recalculé']","['plan','Plan actualisé']");r("Aucun plan recalculé pour l\\'instant.","Aucun plan actualisé pour l\\'instant.")
r("du plan publié, qu\\'il vaut mieux garder","du plan publié, qu\\'il vaut mieux garder",0)
s=s.replace("le plan publié","le plan de départ").replace("du plan publié","du plan de départ")
a=s.index("<h2>Comment le plan est choisi</h2>");b=s.index("${D.etudePlan||''}",a);s=s[:a]+"<h2>Comment le plan est actualisé</h2><p>L'outil part du plan de départ. Il essaie de retirer, d'inverser ou d'ajouter des sens uniques dans les rues les plus empruntées par le transit, à moins de 700 m de vos changements. Il ne garde que ce qui améliore le résultat. Aucun carrefour n'est isolé. Les rues de bus et les rues que vous avez modifiées ne sont jamais touchées. Les filtres ne sont pas recalculés.</p>"+s[b:]
r('#al progress{width:110px;accent-color:var(--link)}','#al .av{flex:1 1 260px;display:grid;grid-template-columns:1fr auto;gap:3px 12px}#al .av progress{grid-column:1/-1;width:100%;height:12px;accent-color:var(--link)}.avp,.avr{text-align:right;font-variant-numeric:tabular-nums}.avt,.avr{color:var(--mute);font-size:14px}')
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'commerces73.py'),encoding='utf8').read())
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'evolution73.py'),encoding='utf8').read())
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'versions73.py'),encoding='utf8').read())
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'situation73.py'),encoding='utf8').read())
exec(open(sys.argv[4],encoding='utf8').read()) if len(sys.argv)>4 and sys.argv[4]!='-' else None
open(sys.argv[3],'w',encoding='utf8').write(s)
