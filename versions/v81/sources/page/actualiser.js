/* Actualiser (v70) : le plan est adapté sur 4 tirages de trajets, puis comparé au plan de départ sur d'autres tirages.
   Le calcul tourne dans plusieurs fils à part et ne part qu'au clic. */
const psrc =
  $('engine').textContent +
  $('optim').textContent +
  `
let S0,n,A,T,Z;const eng=t=>createTrafficEngine(t.od?{...S0,od:t.od,params:{...S0.params,transit_equiv_units:t.units}}:S0,n,{page:true}),pct=(a,b)=>100*(a/b-1),rg=c=>({...c,regles:c.regles.map(r=>({...r,nameIdx:M0.findNameIndex(r.nom)}))});let M0,cid=0;const att={};
const demander=b=>new Promise(ok=>{att[++cid]=ok;self.postMessage({ask:cid,b})});
self.onmessage=async({data:m})=>{try{let o;
 if(m.rep){att[m.rep](m.r);delete att[m.rep];return}
 if(m.k==='init'){S0=ETAT.sim(m.sim,m.sim.situations[m.sit]);n=m.n;A=m.app.map(eng);M0=A[0]||eng({});T=m.test}
 if(m.k==='eval'){const c=rg(m.ctx);Z??=A.map(E=>E.evalPlan([],{...c,interdits:null}));o=A.map((E,i)=>{const x=E.evalPlan(m.b,c);return{q:pct(x.q,Z[i].q),t:pct(x.t,Z[i].t),tr:Float64Array.from(x.tr)}})}
 if(m.k==='chef'){const c=rg(m.ctx),st=M0.etat(0,c.regles,!!c.rep,!!c.parvis),fixe=new Set(Object.keys(M0.brinsRegles(c.regles)).map(Number)),cen=c.rep||c.l15?null:[...fixe].map(e=>S0.nodes[S0.edges[e][0]]);
  o=await OPT.adapter({S:S0,publie:m.pub,open0:st.openLoc,fixe,centres:cen,evalue:demander,etape:(...e)=>self.postMessage({etape:e})})}
 if(m.k==='cmp'){const c=rg(m.ctx);o=T.map(t=>{const E=eng(t),r=m.plans.map(b=>E.evalPlan(b,c));self.postMessage({av:1});return[pct(r[1].q,r[0].q),pct(r[1].t,r[0].t)]})}
 self.postMessage({o})}catch(e){self.postMessage({err:String(e&&e.message||e)})}}`;
async function recalcul() {
  if (RC) return;
  RCE = null;
  const sg0 = sig(),
    regles = rmap(),
    PUB = PB(),
    ctx = { regles, rep: S.rep, parvis: S.rep, l15: S.l15, interdits: VA().interdits };
  const tir = [{}, ...D.tir.app].slice(0, 4),
    W = Math.max(1, Math.min(4, navigator.hardwareConcurrency || 4)),
    url = URL.createObjectURL(new Blob([psrc], { type: 'text/javascript' })),
    ws = Array.from({ length: W + 1 }, () => new Worker(url)),
    chef = ws[W],
    nb = (3.3 * Math.ceil(D.tir.test.length / W)) / Math.ceil(tir.length / W);
  let rej0;
  const me = (RC = {
    p: 0,
    t: 'Préparation',
    fait: 0,
    tot: 32 + nb,
    fin() {
      clearInterval(hor);
      ws.forEach(w => w.terminate());
      URL.revokeObjectURL(url);
      rej0?.('stop');
    },
  });
  hor = setInterval(avance, 1000);
  alertes();
  avance();
  const stop = new Promise((_, j) => (rej0 = j));
  stop.catch(() => {}); /* avancement : une unité = un plan essayé. Le temps restant vient de la vitesse mesurée depuis le premier essai. */
  const pas = k => {
      const n = performance.now();
      if (!me.t1) {
        me.t1 = n;
        me.f1 = k;
      }
      me.fait += k;
      me.p = Math.max(me.p, Math.min(0.99, me.fait / me.tot));
      if (me.fait - me.f1 >= 3) me.finA = n + ((n - me.t1) / (me.fait - me.f1)) * Math.max(0, me.tot - me.fait);
      avance();
    },
    suivre = ([k, i, n]) => {
      if (k === 'rues') {
        me.t = `Essai ${i} sur ${n}`;
        me.tot = 1 + n + 5 + nb;
      } else {
        if (!i) me.tot = me.fait + n + nb;
        me.t = n ? `Réglage ${Math.max(1, i)} sur ${n}` : 'Fin des essais';
      }
      avance();
    };
  const dem = (w, m, ask) =>
    Promise.race([
      stop,
      new Promise((ok, ko) => {
        w.onmessage = ({ data: d }) => {
          if (d.etape) return suivre(d.etape);
          if (d.ask) return ask(d).then(r => w.postMessage({ rep: d.ask, r }), ko);
          if (d.av) return pas(nb / D.tir.test.length);
          d.err ? ko(d.err) : ok(d.o);
        };
        w.onerror = e => ko(e.message || 'erreur');
        w.postMessage(m);
      }),
    ]);
  const tous = f => Promise.all(ws.slice(0, W).map((w, i) => dem(w, f(i))));
  /* résultats remis dans l'ordre des tirages (v77) : la somme ne dépend plus du nombre de fils, donc de l'appareil */
  const ordre = l => l[0].flatMap((_, j) => l.map(x => x[j])).filter(x => x !== undefined);
  try {
    const t0 = performance.now(),
      ini = (a, t) => ({ k: 'init', sim: SIMC, sit: S.sit, n: C.length, app: a, test: t });
    await Promise.all([
      tous(i =>
        ini(
          tir.filter((_, j) => j % W === i),
          D.tir.test.filter((_, j) => j % W === i),
        ),
      ),
      dem(chef, ini([], [])),
    ]);
    const x = await dem(chef, { k: 'chef', ctx, pub: PUB }, async ({ b }) => {
      const R = ordre(await tous(() => ({ k: 'eval', ctx, b }))),
        n = R.length,
        tr = new Float64Array(E0.length);
      R.forEach(r => {
        for (let i = 0; i < tr.length; i++) tr[i] += r.tr[i] / n;
      });
      pas(1);
      return { q: R.reduce((s, r) => s + r.q, 0) / n, t: R.reduce((s, r) => s + r.t, 0) / n, tr };
    });
    const garde = x.brins.slice().sort().join() === PUB.slice().sort().join(),
      V = garde ? [] : ((me.t = 'Vérification'), avance(), ordre(await tous(() => ({ k: 'cmp', ctx, plans: [PUB, x.brins] })))),
      ms = k => {
        const a = V.map(v => v[k]),
          m = a.reduce((p, q) => p + q, 0) / a.length;
        return [m, Math.sqrt(a.reduce((p, q) => p + (q - m) ** 2, 0) / (a.length - 1) / a.length)];
      };
    RC_S = (performance.now() - t0) / 1000;
    me.fin();
    RC = null;
    const cmp = garde ? { q: [0, 0], t: [0, 0], n: 0, app: tir.length } : { q: ms(0), t: ms(1), n: V.length, app: tir.length };
    /* on ne remplace le plan que si le nouveau n'est pas moins bon sur les tirages de contrôle */
    const pire = !garde && (cmp.q[0] > 0 || avis(cmp)[0] === 'pire');
    S.plan = { brins: garde || pire ? PUB : x.brins, garde: garde || pire, cmp, sig: sg0, regles: regles.length, s: Math.round(RC_S) };
    if (S.sc === 1) upd();
    else alertes();
    if ($('dlg').open) pane();
  } catch (e) {
    if (RC !== me) return;
    me.fin();
    RC = null;
    RCE = String(e);
    alertes();
  }
}
let RC_S = 0,
  hor = 0;
/* texte et barre d'avancement, mis à jour sans redessiner le bandeau */
const resteTxt = () => {
  if (!RC?.finA) return 'estimation du temps…';
  const s = Math.ceil((RC.finA - performance.now()) / 5e3) * 5;
  return s <= 5 ? 'presque fini' : s < 90 ? `encore environ ${s} s` : `encore environ ${Math.round(s / 60)} min`;
};
function avance() {
  const z = $('al').querySelector('.av');
  if (!z || !RC) return;
  const c = Math.floor(RC.p * 100);
  z.querySelector('progress').value = RC.p;
  z.querySelector('.avp').textContent = c + ' %';
  z.querySelector('.avt').textContent = RC.t;
  z.querySelector('.avr').textContent = resteTxt();
}
