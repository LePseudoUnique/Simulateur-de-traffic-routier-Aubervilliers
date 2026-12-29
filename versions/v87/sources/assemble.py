"""Assemble la page autonome. usage : assemble.py donnees.json moteur.js sortie.html
La page est dans page/ : page.html (structure), style.css, et les fichiers de page/ordre.txt, collés dans cet ordre."""
import base64, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)) + '/'
lit = lambda p: open(p, encoding='utf8').read()
donnees = lit(sys.argv[1])
ordre = [l.strip() for l in lit(H + 'page/ordre.txt').splitlines() if l.strip() and l[0] != '#']
manque = {f for f in os.listdir(H + 'page') if f.endswith('.js')} - set(ordre)
assert not manque, f'fichiers absents de page/ordre.txt : {manque}'
parties = {
    '/*VERSION*/': json.loads(donnees)['versions'][0]['v'],
    '/*LEAFLETCSS*/': re.sub(r'url\([^)]*\)', 'none', lit(H + 'leaflet.css')),
    '/*STYLE*/': lit(H + 'page/style.css'),
    '/*FONT*/': base64.b64encode(open(H + 'overpass-latin-wght-normal.woff2', 'rb').read()).decode(),
    '/*DATA*/': donnees.replace('</', '<\\/'),
    '/*ENGINE*/': lit(sys.argv[2]) + '\n' + lit(H + 'etats.js'),
    '/*OPTIM*/': lit(H + 'optim.js'),
    '/*LEAFLET*/': lit(H + 'leaflet.js').replace('//# sourceMappingURL=leaflet.js.map', ''),
    '/*PAGE*/': '\n'.join(lit(H + 'page/' + f) for f in ordre),
}
page = lit(H + 'page/page.html')
for k, v in parties.items():
    assert page.count(k) == 1, k
    a, b = page.split(k, 1)
    page = a + v + b
open(sys.argv[3], 'w', encoding='utf8').write(page)
print(f'{sys.argv[3]} : {len(page.encode()) / 1e6:.2f} Mo')
