import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=_os.path.dirname(SRC)
import sqlite3,json,struct
from shapely import wkb
from shapely.geometry import mapping
c=sqlite3.connect(SRC_D+'/extract/input/g2024/p.gpkg')
X0,X1,Y0,Y1=198810.046875,266960.046875,9743315.5,9817555.5
W,H=X1-X0,Y1-Y0
def geom(b):
    flags=b[3]; e=(flags>>1)&7; off=8+{0:0,1:32,2:48,3:48,4:64}[e]
    return wkb.loads(bytes(b[off:]))
def P(x,y): return f'{round((x-X0)/W*2350)} {round((Y1-y)/H*2560)}'
def ring(cs,close=True):
    pts=[]
    for x,y,*_ in cs:
        q=P(x,y)
        if not pts or pts[-1]!=q: pts.append(q)
    return 'M'+' L'.join(pts)+(' Z' if close else '')
def path(g,tol=40):
    g=g.simplify(tol,preserve_topology=True)
    out=[]
    geoms=getattr(g,'geoms',[g])
    for p in geoms:
        if p.geom_type=='Polygon':
            out.append(ring(p.exterior.coords)); out+= [ring(i.coords) for i in p.interiors]
        elif p.geom_type=='LineString': out.append(ring(p.coords,False))
    return ' '.join(out)
G={}
G['das']=path(geom(c.execute('select geom from Batas_DAS').fetchone()[0]),30)
G['lake']=path(geom(c.execute('select geom from Danau_Poso').fetchone()[0]),30)
riv={}
for b,o in c.execute('select geom,strmOrder from Sungai'):
    riv.setdefault(o,[]).append(path(geom(b),40))
G['riv']={o:' '.join(v) for o,v in riv.items()}
z=[]
for b,n,u,l in c.execute('select geom,zona,urut,luas_km2 from Zona_CH where bulan=1 order by urut'):
    g=geom(b); rp=g.representative_point()
    z.append({'n':n,'p':path(g,60),'lx':round((rp.x-X0)/W*100,2),'ly':round((Y1-rp.y)/H*100,2),'luas':round(l,1)})
G['zones']=z
cls={}
for b,m,k in c.execute('select geom,bulan,kelas from CH_kelas'):
    cls.setdefault(m,{}).setdefault(k,[]).append(path(geom(b),90))
G['cls']={m:{k:' '.join(v) for k,v in d.items()} for m,d in cls.items()}
iso={}
for b,m,ch in c.execute('select geom,bulan,ch from Isohyet'):
    iso.setdefault(m,[]).append(path(geom(b),40))
G['iso']={m:' '.join(v) for m,v in iso.items()}
G['zch']={}
for m,n,v in c.execute('select bulan,zona,ch_idw from Zona_CH order by bulan,urut'):
    G['zch'].setdefault(m,[]).append(round(v,1))
G['bulan']=[dict(m=r[0],nama=r[1],idw=round(r[2],1),th=r[3],n=r[4],mn=round(r[5],1),mx=round(r[6],1),ket=r[7]) for r in c.execute('select bulan,nama,ch_das,ch_thiessen,n_sta,ch_min,ch_max,ket from Bulan order by bulan')]
G['arr']={}
for s,m,ch,h,hb,d in c.execute('select stasiun,bulan,ch,hari,hari_bln,dipakai from ARR_bulanan'):
    G['arr'].setdefault(m,{})[s]=[ch,h,hb,d]
json.dump(G,open(SRC_D+'/geo2024.json','w'))
import os
print(os.path.getsize(SRC_D+'/geo2024.json'))
print({k:len(json.dumps(v)) for k,v in G.items()})
