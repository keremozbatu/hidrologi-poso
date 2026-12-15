import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=_os.path.dirname(SRC)
import openpyxl,json,datetime as dt
from pyproj import Transformer
IN=SRC_D+'/extract/input/'
D={}
r3=lambda v:None if v is None or isinstance(v,str) else round(float(v),3)
wb=openpyxl.load_workbook(IN+'f1d6e36b-01._Analisa_Hidrologi_Base.xlsx',read_only=True,data_only=True)
# daily base
base=[]
for r in wb['Base Dashboard'].iter_rows(min_row=4,max_col=8,values_only=True):
    if hasattr(r[0],'strftime') and r[4]: base.append([r[0].strftime('%Y-%m-%d'),r3(r[3]),r3(r[4]),r3(r[5]),r3(r[6]),r3(r[7])])
D['base']=base
el={}
for d,ch,e,o,i,ev in base: el.setdefault(d[:4],[]).append(e)
D['elYear']={y:[round(v,3) for v in a] for y,a in el.items()}
# simulasi 2026 daily
sim=[]
for r in wb['Simulasi Air'].iter_rows(min_row=5,max_col=9,values_only=True):
    if hasattr(r[0],'strftime') and r[1] is not None: sim.append([r[0].strftime('%Y-%m-%d'),r3(r[1]),r3(r[3]),r3(r[6]),r[7]])
D['sim']=sim
# ECE monthly
ece=[]
for r in wb['ECE'].iter_rows(min_row=7,max_row=18,max_col=17,values_only=True):
    ece.append({'b':r[0],'ece':r[1],'turb':r3(r[4]),'gate':r3(r[5]),'inPlan':r3(r[7]),'inReal':r3(r[8]),'roh':r3(r[10]),'mw':r3(r[11]),'elEnd':r3(r[12]),'base':r[13],'peak':r[15],'dEl':r3(r[16])})
D['ece']=ece
prod=[]
for r in wb['Perbandingan ECE'].iter_rows(min_row=6,max_row=17,max_col=9,values_only=True):
    prod.append({'b':r[1],'plan':r[2],'real':r3(r[3])})
D['prod']=prod
# storage curve (gabungan)
curve=[]
for r in wb['Kurva Tampungan'].iter_rows(min_row=3,max_row=12,max_col=4,values_only=True):
    curve.append([r[0],round(r[3])])
D['curve']=curve
# Nov rain
ws=openpyxl.load_workbook(IN+'01b8a013-Data_Curah_Hujan_NOV_2026.xlsx',read_only=True,data_only=True)
rows=list(ws['Rekap'].iter_rows(min_row=8,max_row=37,max_col=8,values_only=True))
D['rainNov']=[[r3(v) for v in r[1:]] for r in rows]
cat=list(ws['Catchment'].iter_rows(min_row=9,max_row=38,max_col=12,values_only=True))
D['rainCatNov']=[r3(r[11]) for r in cat]
# Nov AWLR
ws=openpyxl.load_workbook(IN+'b4271951-Data_Level_Muka_Air_NOV_2026.xlsx',read_only=True,data_only=True)
rows=list(ws['Rekap'].iter_rows(min_row=6,max_row=35,max_col=20,values_only=True))
D['awlrNov']=[[r3(v) for v in r[1:]] for r in rows]
# Nov klim
ws=openpyxl.load_workbook(IN+'333ad0e8-Data_Klimatologi_NOV_2026.xlsx',read_only=True,data_only=True)
rows=list(ws['Rekap'].iter_rows(min_row=6,max_row=35,max_col=20,values_only=True))
D['klimNov']=[[r3(r[3]),r3(r[1]),r3(r[2]),r3(r[6]),r3(r[9]),r3(r[12]),r3(r[15]),r[17],r3(r[19])] for r in rows]
# stations
ws=openpyxl.load_workbook(IN+'cc6bbacd-Data_Histori_Stasiun_Telemetri_Poso_2026-12-02.xlsx',read_only=True,data_only=True)
tr=Transformer.from_crs(4326,32751,always_xy=True)
X0,X1,Y0,Y1=198810.046875,266960.046875,9743315.5,9817555.5
st=[]
for r in ws['Daftar Stasiun'].iter_rows(min_row=4,max_row=21,max_col=20,values_only=True):
    x,y=tr.transform(r[10],r[9])
    st.append({'no':r[0],'nama':r[1],'sta':r[2],'jenis':r[3],'sensor':r[4],'area':r[5],'subdas':r[6],'lokasi':r[7],'dms':r[8],'lat':r[9],'lon':r[10],'datum':r[11],'mulai':r[13],'akhir':r[14],'status':r[17],'pindah':r[18],'ket':r[19],'px':round((x-X0)/(X1-X0)*100,2),'py':round((Y1-y)/(Y1-Y0)*100,2)})
D['st']=st
mv=[]
for r in ws['Histori Pemindahan'].iter_rows(min_row=4,max_row=8,max_col=18,values_only=True):
    mv.append({'nama':r[1],'jenis':r[3],'thn':r[4],'tgl':r[5].strftime('%Y-%m-%d') if hasattr(r[5],'strftime') else r[5],'lama':r[6],'baru':r[10],'datum':r[13],'jarak':r[14],'kat':r[15],'alasan':r[16]})
D['mv']=mv
json.dump(D,open(SRC_D+'/data.json','w'),ensure_ascii=False,default=str)
for s in st: print(s['nama'],s['px'],s['py'],s['status'])
print(len(base),base[-1],len(sim),sim[-1])
