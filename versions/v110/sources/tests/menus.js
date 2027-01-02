/* Les contrôles écrits avant la v85 passaient par les menus « plan », « projets » et « ville », retirés de la page. Ce fichier fait le même choix par le code de partage.
   require('./menus.js') en tête du contrôle : page.click('[data-m=sc]') puis page.click('[data-k="sc:4"]') marchent comme avant. */
const { chromium } = require('playwright'), lancer = chromium.launch.bind(chromium);
chromium.launch = async o => { const b = await lancer(o), nc = b.newContext.bind(b); b.newContext = async x => { const c = await nc(x), np = c.newPage.bind(c); c.newPage = async () => anciens(await np()); return c; }; return b; };
const anciens = p => {
  const clic = p.click.bind(p), loc = p.locator.bind(p); let mode = null;
  const ancien = s => typeof s === 'string' && /data-m="?(sc|pj|sit|prd)\b/.test(s), choix = s => typeof s === 'string' && s.match(/^(?:#menu )?\[data-k="?(sc|va|sit|rep|l15|prd)(?::(\w+))?"?\]$/);
  const poser = async (k, v) => { await p.evaluate(([k, v]) => {
    document.getElementById('b_part').click(); const u = document.getElementById('p_url').value; document.getElementById('part').close();
    const q = new URLSearchParams(u.slice(u.indexOf('#') + 1));
    if (k === 'sit') q.set('ville', v); else if (k === 'prd') q.set('heure', v === 'jour' ? 8 : v); else if (k === 'rep' || k === 'l15') q.has(k) ? q.delete(k) : q.set(k, 1); else { q.set('plan', v); ['prop', 'mel', 'laisser'].forEach(x => q.delete(x)); }
    history.replaceState(null, '', location.pathname); location.hash = q.toString(); }, [k, v]); await p.waitForTimeout(150); };
  p.click = async (s, o) => { if (ancien(s)) { mode = s; return; } const m = mode && choix(s); if (m) return poser(m[1], m[2]); if (s !== '#jx') mode = null; return clic(s, o); };
  p.locator = (s, o) => { const m = mode && choix(s); if (ancien(s)) return { count: async () => 1, isVisible: async () => true, click: async () => { mode = s; } }; if (!m) return loc(s, o);
    const n = m[1] === 'sc' ? +/^[0-5]$/.test(m[2]) : m[1] === 'va' ? +/^1[bc]?$/.test(m[2]) : 1, f = { count: async () => n, isVisible: async () => !!n, click: () => poser(m[1], m[2]) }; f.first = () => f; return f; };
  return p;
};
