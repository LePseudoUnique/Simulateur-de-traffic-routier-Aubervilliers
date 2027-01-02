/* Bandeau en deux parties (v104). Sur un écran étroit, chaque partie est repliée : page.click('#ask [data-m=ru]') l'ouvre d'abord, comme le ferait une personne.
   require('./etapes.js') en tête du contrôle. */
const { chromium } = require('playwright'), lancer = chromium.launch.bind(chromium);
chromium.launch = async o => {
  const b = await lancer(o), nc = b.newContext.bind(b);
  b.newContext = async x => {
    const c = await nc(x), np = c.newPage.bind(c);
    c.newPage = async () => {
      const p = await np(), clic = p.click.bind(p);
      p.click = async (s, o) => {
        const m = typeof s === 'string' && s.match(/^(?:#ask )?\[data-m="?(ctx|proj|ru|reg|sug)"?\]$/);
        if (m) {
          const pli = `#ask [data-pli="${/reg|sug/.test(m[1]) ? 1 : 0}"]`;
          if (await p.locator(pli + '[aria-expanded=false]').isVisible()) await clic(pli);
          s = `#ask [data-m=${m[1]}]`;
        }
        return clic(s, o);
      };
      return p;
    };
    return c;
  };
  return b;
};
