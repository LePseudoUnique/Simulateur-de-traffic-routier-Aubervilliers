# mesure des barres de la carte Systra, à droite et à gauche du sens de la ligne CSV (Visum : barre à droite du sens de marche)
import csv,math,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
IM=[(np.asarray(Image.open('mp-000.jpg').convert('RGB')).astype(float),173.4,310.9,.3336),(np.asarray(Image.open('mp-001.jpg').convert('RGB')).astype(float),239.2,285.7,.3344)]
def px(la,lo,m): return m[1]+(lo-2.37124)*73100*m[3], m[2]-(la-48.91529)*111200*m[3]
def prof(m,la,lo,az):
    x,y=px(la,lo,m);a=math.radians(az);d=(math.sin(a),-math.cos(a));n=(math.cos(a),math.sin(a)) # n : à droite du sens
    s=np.arange(-14,14.01,.1);acc=0;P=[]
    for t in(-6,-3,0,3,6):
        X=x+d[0]*t+n[0]*s;Y=y+d[1]*t+n[1]*s
        P.append(np.stack([map_coordinates(m[0][:,:,c],[Y,X],order=1,mode='nearest') for c in range(3)],1))
    P=np.median(P,0);sat=P.max(1)-P.min(1);lum=P.sum(1)/3
    return s,sat,lum
def mesure(m,la,lo,az):
    s,sat,lum=prof(m,la,lo,az)
    col=sat>75
    # bloc coloré le plus proche du centre
    idx=np.flatnonzero(col&(abs(s)<9))
    if not len(idx): return None
    # ligne médiane = minimum de luminosité relatif dans la zone colorée (+/-1 px)
    z=np.flatnonzero((s>=s[idx[0]]-1)&(s<=s[idx[-1]]+1))
    c=z[np.argmin(lum[z])]
    g=(col[:c]).sum()*.1;r=(col[c:]).sum()*.1
    return round(g,1),round(r,1),round(s[c],1)
if __name__=='__main__':
    for r in csv.DictReader(open('v79c/trafics_systra_57.csv',encoding='utf-8-sig'),delimiter=';'):
        o=[mesure(m,float(r['lat']),float(r['lon']),float(r['az'])) for m in IM]
        f=lambda v,o:'%4s g/d %s'%(int(float(v)),o)
        print('%-34s az%3d c%s | HPM %s | HPS %s'%(r['rue'][:34],float(r['az']),r['cible'],f(r['hpm'],o[0]),f(r['hps'],o[1])))
