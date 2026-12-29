import base64,sys
ui=open('ui.html',encoding='utf8').read(); n='npm/node_modules/'
css=open(n+'leaflet/dist/leaflet.css').read()
import re
css=re.sub(r'url\([^)]*\)','none',css)
parts={'/*LEAFLETCSS*/':css,'/*FONT*/':base64.b64encode(open(n+'@fontsource-variable/overpass/files/overpass-latin-wght-normal.woff2','rb').read()).decode(),
'/*DATA*/':open(sys.argv[2],encoding='utf8').read().replace('</','<\\/'),'/*ENGINE*/':open('engine.js',encoding='utf8').read(),'/*LEAFLET*/':open(n+'leaflet/dist/leaflet.js').read().replace('//# sourceMappingURL=leaflet.js.map','')}
for k,v in parts.items():
    assert ui.count(k)==1,k
for k,v in parts.items():
    a,b=ui.split(k,1); ui=a+v+b
open(sys.argv[1],'w',encoding='utf8').write(ui); print(len(ui))
