import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=_os.path.dirname(SRC)
import openpyxl,glob,datetime,json,collections,calendar,statistics as stt
X=SRC_D+'/extract/input/telemetri/'
OUT=SRC_D+'/tele.json'
def num(v):
    if isinstance(v,bool): return None
    if isinstance(v,(int,float)): return float(v)
    if isinstance(v,str):
        s=v.strip().replace(',','.')
        try: return float(s)
        except: return None
    return None
def up(v): return str(v).replace('\n',' ').strip().upper() if v is not None else ''
def rows_of(ws,n=60): return [list(r) for r in ws.iter_rows(max_row=n,values_only=True)]
def hdr_row(R):
    for i,r in enumerate(R):
        if up(r[0]) in ('TGL','TANGGAL'): return i
    raise ValueError('no TGL')
def data_rows(R,start):
    out={}
    for r in R[start:]:
        d=r[0]
        if isinstance(d,datetime.datetime): out[d.date()]=r
    return out
def ffill(r):
    o=[];last=''
    for v in r:
        if up(v): last=up(v)
        o.append(last)
    return o
def ftype(R):
    t=' '.join(up(x) for r in R[:3] for x in r if x)
    return 'CH' if 'CURAH' in t else ('LV' if ('MUKA' in t or 'ELEVASI' in t or 'TMA' in t) else 'KL')
def month_of(dr):
    c=collections.Counter((d.year,d.month) for d in dr)
    return c.most_common(1)[0][0]
CHN={'TENTENA':'Tentena','SALUKAIA':'Salukaia','PANJO':'Panjo','MAYOA':'Mayasari','MAYASARI':'Mayasari','TINDOLI':'Tindoli','SULEWANA':'Sulewana','PANDIRI':'Pandiri'}
def p_ch(wb,R):
    h=hdr_row(R)
    # station names: first row after header holding TENTENA
    sr=next(i for i in range(h,h+4) if any(up(x)=='TENTENA' for x in R[i]))
    cols={};cac=None
    for j,x in enumerate(R[sr]):
        u=up(x)
        if u in CHN: cols[CHN[u]]=j
        elif 'RATA' in u: cac=j
    dr=data_rows(R,sr+1); y,m=month_of(dr); nd=calendar.monthrange(y,m)[1]
    st={n:[num(dr[datetime.date(y,m,d)][j]) if datetime.date(y,m,d) in dr else None for d in range(1,nd+1)] for n,j in cols.items()}
    ca=None
    ws2=wb[wb.sheetnames[1]]; R2=rows_of(ws2)
    try:
        h2=hdr_row(R2); cc=next(j for j,x in enumerate(R2[h2]) if up(x) in ("R'",'R’'))
        d2=data_rows(R2,h2+1)
        ca=[num(d2[datetime.date(y,m,d)][cc]) if datetime.date(y,m,d) in d2 else None for d in range(1,nd+1)]
    except Exception as e:
        if cac is not None: ca=[num(dr[datetime.date(y,m,d)][cac]) if datetime.date(y,m,d) in dr else None for d in range(1,nd+1)]
    return (y,m),{'st':st,'ca':ca,'note':'MAYOA' if any(up(x)=='MAYOA' for x in R[sr]) else ''}
def p_lv(wb,R):
    h=hdr_row(R); g=ffill(R[h]); s=[up(x) for x in R[h+1]]
    dr=data_rows(R,h+2); y,m=month_of(dr); nd=calendar.monthrange(y,m)[1]
    st=collections.OrderedDict()
    for j in range(1,len(s)):
        n=g[j].replace('AWLR','').strip().title()
        if not n or not s[j]: continue
        k='H' if s[j].startswith('H') else ('E' if s[j].startswith('EL') else ('Q' if s[j].startswith('Q') else None))
        if not k: continue
        fac=100 if (k=='H' and '(M)' in s[j]) else 1
        v=[]
        for d in range(1,nd+1):
            r=dr.get(datetime.date(y,m,d)); x=num(r[j]) if r else None
            v.append(None if x is None else x*fac)
        st.setdefault(n,{})[k]=v
        if fac==100: st[n]['m2cm']=True
    return (y,m),{'st':st}
KLG=[('TEMPERATUR','T'),('SUHU','T'),('KELEMBABAN','RH'),('TEKANAN','P'),('SOLAR ENERGY','Sol'),('KECEPATAN ANGIN','W'),('ARAH ANGIN','dir'),('PENGUAPAN','Ev')]
def p_kl(wb,R):
    h=hdr_row(R); g=ffill(R[h]); s=[up(x) for x in R[h+1]]
    dr=data_rows(R,h+2); y,m=month_of(dr); nd=calendar.monthrange(y,m)[1]
    col={}
    for j in range(1,len(g)):
        grp=next((k for t,k in KLG if g[j].startswith(t)),None)
        if not grp: continue
        sub=s[j] if j<len(s) else ''
        if grp=='Ev': col.setdefault('Ev',j); continue
        if grp=='dir':
            if sub.startswith('KET'): col['dir']=j
            continue
        key={'MAX':grp+'x','MIN':grp+'n'}.get(sub,grp if sub.startswith('RATA') else None)
        if key and key not in col: col[key]=j
    out={}
    for k,j in col.items():
        v=[]
        for d in range(1,nd+1):
            r=dr.get(datetime.date(y,m,d)); x=r[j] if r else None
            if k=='dir': v.append(x.strip() if isinstance(x,str) and x.strip() not in ('-','') else None)
            else: v.append(num(x))
        out[k]=v
    return (y,m),out
res={'CH':{},'LV':{},'KL':{}};log=[]
for f in sorted(glob.glob(X+'*.xlsx')):
    wb=openpyxl.load_workbook(f,read_only=True,data_only=True)
    R=rows_of(wb[wb.sheetnames[0]]); t=ftype(R)
    (y,m),d=({'CH':p_ch,'LV':p_lv,'KL':p_kl}[t])(wb,R)
    k=f'{y}-{m:02d}'
    if f.endswith('ama775.xlsx'): k='2023-06'; d['fix']='File di folder Jun 2023 bertanggal Nov 2023 (sel Bulan salah); dipakai sebagai Jun 2023'
    if k in res[t]:
        same=json.dumps(res[t][k],sort_keys=True)==json.dumps(d,sort_keys=True)
        log.append(f'DUP {t} {k} {f[-12:]} identical={same}')
        if same: continue
        k=k+'#'+f[-11:-5]
    res[t][k]=d
json.dump(res,open(OUT,'w'))
for t in res: print(t,len(res[t]),sorted(res[t])[:2],sorted(res[t])[-2:])
print('\n'.join(log))
