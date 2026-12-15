import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=_os.path.dirname(SRC)
# Grid 200 m untuk IDW di browser (Peta DAS): mask DAS + indeks zona sub-DAS + koordinat stasiun ARR.
# Input: extract/input/gpkg/p.gpkg (gpkg QGIS 2026). Output: idw_grid.json
import sqlite3,json
import numpy as np
from shapely import wkb, contains_xy
RES=200.0
c=sqlite3.connect(SRC_D+'/extract/input/gpkg/p.gpkg')
def geom(b):
    e=(b[3]>>1)&7; off=8+{0:0,1:32,2:48,3:48,4:64}[e]
    return wkb.loads(bytes(b[off:]))
das=geom(c.execute('select geom from Batas_DAS').fetchone()[0])
zones=[(n,geom(b)) for b,n in c.execute('select geom,zona from Zona_CH where bulan=1 order by urut')]
# koordinat stasiun: dasar = posisi bulan terakhir 2026 (dipakai untuk bulan baru);
# stm = posisi per bulan yang beda dari dasar (mis. Mayasari pindah), dari gpkg proyek QGIS tiap tahun
sta={}
for b,s in c.execute('select geom,stasiun from ARR_bulanan where bulan=(select max(bulan) from ARR_bulanan)'):
    p=geom(b); sta[s]=[round(p.x,1),round(p.y,1)]
stm={}
for y,d in (('2023','g2023'),('2024','g2024'),('2025','g2025'),('2026','gpkg')):
    f=SRC_D+'/extract/input/'+d+'/p.gpkg'
    if not _os.path.exists(f): print('lewati',f); continue
    for b,s,m in sqlite3.connect(f).execute('select geom,stasiun,bulan from ARR_bulanan'):
        p=geom(b); xy=[round(p.x,1),round(p.y,1)]
        if s in sta and xy!=sta[s]: stm.setdefault(f'{y}-{int(m):02d}',{})[s]=xy
x0,y0,x1,y1=das.bounds
nx=int(np.ceil((x1-x0)/RES)); ny=int(np.ceil((y1-y0)/RES))
xs=x0+RES/2+np.arange(nx)*RES
ys=y1-RES/2-np.arange(ny)*RES          # baris 0 = utara (atas)
X,Y=np.meshgrid(xs,ys)
v=np.zeros(X.shape,dtype=int)
for i,(n,g) in enumerate(zones): v[(v==0)&contains_xy(g,X,Y)]=i+1
inD=contains_xy(das,X,Y)
v[(v==0)&inD]=13                       # di DAS tapi tidak di zona mana pun
v[(v>0)&(v<13)&~inD]+=16               # di zona tapi di luar batas DAS (tepi)
flat=v.ravel().tolist(); rle=[]; i=0
while i<len(flat):
    j=i
    while j<len(flat) and flat[j]==flat[i]: j+=1
    rle.append(f'{flat[i]:x}.{j-i:x}'); i=j
out={'res':RES,'x0':round(x0,1),'y1':round(y1,1),'nx':nx,'ny':ny,'zones':[n for n,_ in zones],'sta':sta,'stm':stm,'rle':','.join(rle)}
json.dump(out,open(SRC_D+'/idw_grid.json','w'),separators=(',',':'))
print(nx,ny,len(out['rle']),'zona',len(zones),'sel DAS',int(inD.sum()),'stasiun',list(sta),'bulan beda posisi',len(stm))
