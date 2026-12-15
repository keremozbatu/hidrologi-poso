import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=_os.path.dirname(SRC)
# Thiessen ulang: batas DAS GPKG (1.918,9 km2), koordinat stasiun terbaru; update data.json & geo.json
import sqlite3,json,openpyxl
from shapely import wkb, voronoi_polygons
from shapely.geometry import MultiPoint
G=SRC_D+'/'
c=sqlite3.connect(SRC_D+'/extract/input/gpkg/p.gpkg')
def geom(b):
    e=(b[3]>>1)&7; return wkb.loads(bytes(b[8+{0:0,1:32,2:48,3:48,4:64}[e]:]))
das=geom(c.execute('select geom from Batas_DAS').fetchone()[0]).buffer(0)
pts={s:geom(b) for s,b in c.execute('select distinct stasiun,geom from ARR_bulanan')}
N6=['Tentena','Salukaia','Panjo','Mayasari','Tindoli','Sulewana']
vor=voronoi_polygons(MultiPoint([pts[n] for n in N6]),extend_to=das.envelope.buffer(50000))
A={}
for cell in vor.geoms:
    for n in N6:
        if cell.contains(pts[n]): A[n]=cell.intersection(das).area/1e6
TOT=das.area/1e6
W={n:A[n]/TOT for n in N6}
D=json.load(open(G+'data.json'))
D['thiessen']={'area':{n:round(A[n],2) for n in N6},'w':{n:round(W[n],5) for n in N6},'tot':round(TOT,1)}
def ch(vals):  # vals dict n->mm or None; renormalisasi bila ada stasiun kosong
    av=[(W[n],v) for n,v in vals.items() if isinstance(v,(int,float))]
    return None if not av else sum(w*v for w,v in av)/sum(w for w,_ in av)
# harian (Raw_CH) -> kolom CH DAS di base
wb=openpyxl.load_workbook(SRC_D+'/extract/input/f1d6e36b-01._Analisa_Hidrologi_Base.xlsx',read_only=True,data_only=True)
raw={r[0].strftime('%Y-%m-%d'):dict(zip(N6,r[1:7])) for r in wb['Raw_CH'].iter_rows(min_row=2,max_col=7,values_only=True) if hasattr(r[0],'strftime')}
for r in D['base']:
    if r[0] in raw:
        v=ch(raw[r[0]]); r[1]=None if v is None else round(v,3)
# Nov R' harian (file CH Nov, 6 sta)
D['rainCatNov']=[round(ch(dict(zip(N6,r[:6]))),3) for r in D['rainNov']]
json.dump(D,open(G+'data.json','w'),ensure_ascii=False,default=str)
# bulanan Thiessen baru untuk panel peta (stasiun 'dipakai' saja)
GJ=json.load(open(G+'geo.json'))
for b in GJ['bulan']:
    a=GJ['arr'][str(b['m'])]
    b['th']=round(ch({n:(a[n][0] if a[n][3] else None) for n in N6}),1)
json.dump(GJ,open(G+'geo.json','w'))
print({n:(round(A[n],1),round(W[n]*100,2)) for n in N6},round(TOT,1))
print('Nov',round(sum(D['rainCatNov']),1),[ (b['m'],b['idw'],b['th']) for b in GJ['bulan']])
