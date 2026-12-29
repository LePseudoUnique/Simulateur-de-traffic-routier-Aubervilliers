"""Assemble la page autonome. Usage : assemble.py donnees.json moteur.js sortie.html (Leaflet et la police sont à côté)."""
import base64,os,re,sys
H=os.path.dirname(os.path.abspath(__file__))+'/'; R=lambda p:open(p,encoding='utf8').read()
ui=R(H+'ui.html')
parts={'/*LEAFLETCSS*/':re.sub(r'url\([^)]*\)','none',R(H+'leaflet.css')),'/*FONT*/':base64.b64encode(open(H+'overpass-latin-wght-normal.woff2','rb').read()).decode(),
'/*DATA*/':R(sys.argv[1]).replace('</','<\\/'),'/*ENGINE*/':R(sys.argv[2])+'\n'+R(H+'etats.js'),'/*OPTIM*/':R(H+'optim.js'),'/*RUES*/':R(H+'rues.js'),'/*CALQUES*/':R(H+'calques.js'),'/*TRAJET*/':R(H+'trajet.js'),'/*MOI*/':R(H+'moi.js'),'/*ACTUALISER*/':R(H+'actualiser.js'),'/*ANIMATION*/':R(H+'animation.js'),'/*RIDEAU*/':R(H+'rideau.js'),'/*PRESENTATION*/':R(H+'presentation.js'),'/*JOURNEE*/':R(H+'journee.js'),'/*LEAFLET*/':R(H+'leaflet.js').replace('//# sourceMappingURL=leaflet.js.map','')}
for k in parts: assert ui.count(k)==1,k
for k,v in parts.items():
    a,b=ui.split(k,1); ui=a+v+b
open(sys.argv[3],'w',encoding='utf8').write(ui); print(len(ui))
