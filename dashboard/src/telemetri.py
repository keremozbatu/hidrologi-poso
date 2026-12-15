import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
import sys,json;sys.path.insert(0,SRC)
from common import *
D=json.load(open(SRC_D+'/data.json'))
SANS="font-family:'IBM Plex Sans',sans-serif"
def f(v,d=1):
    if v is None: return '–'
    s=f'{v:,.{d}f}'.replace(',','X').replace('.',',').replace('X','.')
    return s
def chipS(t,kind):
    c={'ok':('#E7F3EC','#1E5C38'),'bad':('#FBE9E7','#9A1C12'),'warn':('#FBF3E4','#6B4410'),'info':('#E3EEF8','#174F80'),'na':('#EEF1F4','#3D4A59')}[kind]
    return f'<span style="display:inline-block;padding:2px 8px;border-radius:10px;font-size:12px;font-weight:600;background:{c[0]};color:{c[1]};white-space:nowrap">{t}</span>'
def table(cols,rows,minw=0,foot=None,mono=True):
    h='<thead><tr>'+''.join(f'<th scope="col" style="width:{w}%;{"text-align:left" if a=="l" else ""}">{t}</th>' for t,w,a in cols)+'</tr></thead>'
    b=''
    for r in rows:
        b+='<tr>'
        for i,(c,(_,_,a)) in enumerate(zip(r,cols)):
            st=('text-align:left;' if a=='l' else '')+(SANS if a=='l' else '')
            if i==0: b+=f'<th scope="row" style="{st};font-weight:500">{c}</th>'
            else: b+=f'<td style="{st}">{c}</td>'
        b+='</tr>\n'
    ft=''
    if foot:
        ft='<tfoot style="'+MONO+'"><tr>'+''.join((f'<th scope="row" style="text-align:left;{SANS}">{c}</th>' if i==0 else f'<td style="{"text-align:left;"+SANS if cols[i][2]=="l" else ""}">{c}</td>') for i,c in enumerate(foot))+'</tr></tfoot>'
    return f'<div style="overflow-x:auto;margin-top:12px"><table class="t" style="{f"min-width:{minw}px" if minw else ""}">{h}<tbody style="{MONO if mono else ""}">\n{b}</tbody>{ft}</table></div>'
def sec(id,c): return f'<section id="{id}" style="{CARD};scroll-margin-top:16px">\n{c}\n</section>'
def sh(n,t,sub): return f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline"><h2 style="margin:0;font-size:18px;font-weight:600"><span style="color:#1F6FB2">{n}</span> {t}</h2><span style="font-size:12px;color:#5A6675">{sub}</span></div>'
def h3(t,r=''): return f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline;margin-top:22px"><h3 style="margin:0;font-size:14px;font-weight:600">{t}</h3><span style="font-size:12px;color:#5A6675">{r}</span></div>'
def split(l,r,a=3,b=2): return f'<div style="display:flex;flex-wrap:wrap;gap:24px;margin-top:14px"><div style="flex:{a} 1 480px;min-width:0">{l}</div><div style="flex:{b} 1 320px;min-width:0;display:flex;flex-direction:column;gap:12px">{r}</div></div>'
def note(t): return f'<p style="margin:10px 0 0;font-size:12px;color:#5A6675;line-height:1.55">{t}</p>'
def flag(kind,b,t):
    col={'bad':'#B42318','warn':'#B7791F','info':'#1F6FB2','ok':'#2E7D4F'}[kind]
    return f'<div style="display:flex;gap:10px;font-size:13px;line-height:1.45"><span style="flex:none;width:8px;height:8px;margin-top:6px;border-radius:50%;background:{col}"></span><div><b>{b}</b><br><span style="color:#5A6675">{t}</span></div></div>'

# ---------- chart helpers (viewBox 700x300, plot 44..684 x 16..264)
N=30; XW=640/N
def cx(i): return 44+(i+0.5)*XW
def yax(lo,hi,step,dec=0,unit=''):
    g='<g stroke="#E6EAEF">';t='<g font-size="12" fill="#5A6675" text-anchor="end">'
    v=lo
    while v<=hi+1e-9:
        y=264-(v-lo)/(hi-lo)*248
        g+=f'<line x1="44" x2="684" y1="{y:.1f}" y2="{y:.1f}"></line>'
        t+=f'<text x="38" y="{y+4:.1f}">{f(v,dec)}</text>'
        v+=step
    return g+'</g>'+t+'</g>'+(f'<text x="44" y="10" font-size="11" fill="#5A6675">{unit}</text>' if unit else '')
XL='<g font-size="12" fill="#5A6675" text-anchor="middle">'+''.join(f'<text x="{cx(d-1):.1f}" y="284">{d}</text>' for d in (1,5,10,15,20,25,30))+'<text x="684" y="298" text-anchor="end" font-size="11">November 2026</text></g>'
def svg(label,inner,h=300):
    return f'<svg role="img" aria-label="{label}" viewBox="0 0 700 {h}" style="width:100%;height:auto;margin-top:12px;font-family:\'IBM Plex Mono\',monospace">\n{inner}\n</svg>'
def path(vals,lo,hi):
    p='';pen=False
    for i,v in enumerate(vals):
        if v is None: pen=False;continue
        y=264-(v-lo)/(hi-lo)*248
        p+=('L' if pen else 'M')+f'{cx(i):.1f} {y:.1f} ';pen=True
    return p.strip()

# ================= 1 ARR
rain=D['rainNov']; Rc=D['rainCatNov']
NAMES=['Tentena','Salukaia','Panjo','Mayasari','Tindoli','Sulewana','Pandiri']
LUAS=[152.96,527.99,456.65,374.35,242.75,None,None]
mx=max(Rc); mi=Rc.index(mx)
bars=''.join(f'<rect x="{cx(i)-8:.1f}" y="{264-v/40*248:.1f}" width="16" height="{v/40*248:.1f}" fill="#4F8FC9"><title>{i+1} Nov: {f(v)} mm</title></rect>' for i,v in enumerate(Rc) if v>0)
hieto=h2("Hietograf CH rata-rata C.A. Danau Poso (Thiessen)",'<span style="font-size:12px;color:#5A6675">mm/hari</span>')+svg('Grafik batang curah hujan rata-rata catchment Danau Poso harian November 2026',
 yax(0,40,10,unit='mm')+bars+f'<text x="{cx(mi):.1f}" y="{264-mx/40*248-6:.1f}" font-size="12" fill="#14202E" text-anchor="middle" font-weight="600">{f(mx)}</text>'+XL)
arrRows=[]
for k,n in enumerate(NAMES):
    c=[r[k] for r in rain]; m=max(c)
    hil=k>=5
    arrRows.append([n,'Hilir' if hil else 'Catchment',f(LUAS[k]) if LUAS[k] else '–',f(LUAS[k]/1754.7*100,1) if LUAS[k] else '–',f(sum(c)),str(sum(v>0 for v in c)),f'{f(m)} <span style="color:#5A6675">({c.index(m)+1})</span>'])
arrTbl=h2('Rekap stasiun ARR · November 2026')+table([('Stasiun',20,'l'),('Area',16,'l'),('Luas (km²)',14,'r'),('Bobot (%)',12,'r'),('ΣR (mm)',13,'r'),('HH',8,'r'),('Maks (tgl)',17,'r')],arrRows,
 foot=['Rata-rata C.A.','Thiessen 5 sta','1.754,7','100',f(sum(Rc)),str(sum(v>=1 for v in Rc)),f'{f(mx)} <span style="color:#5A6675">({mi+1})</span>'])+note('Data 30/30 hari di 7 stasiun, tidak ada nilai kosong. HH = hari hujan (R &gt; 0); HH C.A. memakai R′ ≥ 1 mm. Sulewana &amp; Pandiri di hilir, tidak masuk Thiessen danau.')
def rc(v):
    if v==0: return '#EEF1F4'
    if v<5: return '#D6E6F4'
    if v<20: return '#9CC3E6'
    if v<50: return '#4F8FC9'
    return '#1A4F80'
HM=''
cw=586/30
for k,n in enumerate(NAMES):
    y=8+k*24
    HM+=f'<text x="96" y="{y+15}" font-size="12" fill="#14202E" text-anchor="end" font-family="IBM Plex Sans">{n}</text>'
    for i in range(30):
        v=rain[i][k]
        HM+=f'<rect x="{104+i*cw:.1f}" y="{y}" width="{cw-2:.1f}" height="20" rx="2" fill="{rc(v)}"><title>{n} {i+1} Nov: {f(v)} mm</title></rect>'
        if v>=50: HM+=f'<text x="{104+i*cw+cw/2-1:.1f}" y="{y+14}" font-size="9" fill="#fff" text-anchor="middle">{round(v)}</text>'
HM+='<g font-size="11" fill="#5A6675" text-anchor="middle">'+''.join(f'<text x="{104+(d-1)*cw+cw/2-1:.1f}" y="188">{d}</text>' for d in (1,5,10,15,20,25,30))+'</g>'
heat=h3('Matriks CH harian per stasiun','angka di sel = hari ≥ 50 mm')+f'<svg role="img" aria-label="Matriks curah hujan harian tujuh stasiun ARR November 2026" viewBox="0 0 700 196" style="width:100%;height:auto;margin-top:10px;font-family:\'IBM Plex Mono\',monospace">{HM}</svg>'+leg([('width:14px;height:10px;background:#EEF1F4;border:1px solid #DDE2E8','0'),('width:14px;height:10px;background:#D6E6F4','&lt; 5'),('width:14px;height:10px;background:#9CC3E6','5–20'),('width:14px;height:10px;background:#4F8FC9','20–50'),('width:14px;height:10px;background:#1A4F80','≥ 50 mm')])
arr_=sh('1','Data Stasiun ARR','7 stasiun · tipping bucket · CH kumulatif harian')+split(hieto+heat,arrTbl+'<div style="border-top:1px solid #E6EAEF;padding-top:12px;display:flex;flex-direction:column;gap:10px">'+
 flag('warn','Luas &amp; bobot Thiessen beda antar file','File CH Nov: 5 sta, 1.754,7 km² (Tentena 8,7%). Analisa Hidrologi Base: 6 sta, 1.920,7 km² (Tentena 14,6%, Mayasari lokasi lama/Mayoa). GPKG: batas DAS 1.918,9 km². Halaman ini mengikuti file CH Nov.')+
 flag('info','Hujan terbesar',f'R′ C.A. maks {f(mx)} mm ({mi+1} Nov). Stasiun: Salukaia 88,2 mm (28 Nov). Mayasari ΣR tertinggi 304,4 mm. ΣR′ Nov {f(sum(Rc))} mm.')+'</div>',1,1)
arr=sh('1','Data Stasiun ARR','7 stasiun · tipping bucket · CH kumulatif harian')+f'<div style="display:flex;flex-wrap:wrap;gap:24px;margin-top:14px"><div style="flex:1 1 480px;min-width:0">{hieto}</div><div style="flex:1 1 480px;min-width:0">{heat}</div></div>' if SITE else arr_

# ================= 2 AWLR
A=D['awlrNov']
pam=[r[3] for r in A]; dam=[r[1] for r in A]
lo,hi=508.0,509.6
awlrChart=h2('Elevasi muka air · AWLR Pamona (outlet danau) &amp; Dam',leg([('width:14px;height:3px;background:#1F6FB2','Pamona'),('width:14px;height:3px;background:#C2621A','Dam')]))+svg('Grafik elevasi harian AWLR Pamona dan AWLR Dam November 2026',
 yax(lo,hi,0.4,1,'mdpl')+f'<path d="{path(pam,lo,hi)}" fill="none" stroke="#1F6FB2" stroke-width="2.5" stroke-linejoin="round"></path><path d="{path(dam,lo,hi)}" fill="none" stroke="#C2621A" stroke-width="2.5" stroke-linejoin="round"></path>'+
 f'<text x="680" y="{264-(pam[-1]-lo)/(hi-lo)*248-8:.1f}" font-size="12" fill="#174F80" text-anchor="end">{f(pam[-1],3)}</text><text x="680" y="{264-(dam[-1]-lo)/(hi-lo)*248+18:.1f}" font-size="12" fill="#8A4210" text-anchor="end">{f(dam[-1],3)}</text>'+XL)
awlrFlags='<h2 style="margin:0;font-size:16px;font-weight:600">Catatan kualitas data AWLR</h2>'+'<div style="display:flex;flex-direction:column;gap:12px">'+\
 flag('ok','El = datum + H/100 konsisten','Dicek di 7 stasiun, selisih &lt; 1 mm.')+\
 flag('ok','Danau di bawah WLO sepanjang Nov',f'Pamona {f(min(pam),3)}–{f(max(pam),3)} mdpl, 66–92 cm di bawah WLO 510,10. Min 18 Nov sama dengan data harian Dashboard.')+\
 flag('bad','Meko: H datar 50 cm','24/30 hari H = 50,0 cm &amp; Q = 8,75 m³/s. Dugaan sensor tertimbun sedimen / di bawah nol.')+\
 flag('bad','Tomasa: Q hampir konstan','H 59–96 cm tapi Q 15,65–15,66 m³/s. Rating curve perlu dicek.')+\
 flag('warn','Sayo: belum ada debit','Stasiun baru 2026, rating curve belum tersedia.')+'</div>'
def spark(vals):
    v=[x for x in vals if x is not None]; a,b=min(v),max(v); rng=(b-a) or 1
    p=' '.join(('M' if i==0 else 'L')+f'{2+i*116/29:.1f} {26-(x-a)/rng*22:.1f}' for i,x in enumerate(vals) if x is not None)
    return f'<svg aria-hidden="true" viewBox="0 0 120 28" width="120" height="28" style="vertical-align:middle"><path d="{p}" fill="none" stroke="#1F6FB2" stroke-width="1.5"></path></svg>'
S=[('Dam','Hilir · bendungan',495.5,0,1,None,'FMX21',chipS('Baik','ok')),('Pamona','Outlet danau',509.567,2,3,None,'TL231',chipS('Baik','ok')),('Meko','Catchment danau',511.488,4,5,6,'TL231',chipS('Sensor datar','bad')),('Kodina','Catchment danau',527.253,7,8,9,'TL231',chipS('Baik','ok')),('Tomasa','Hilir sungai',15.479,10,11,12,'TL231',chipS('Cek rating','bad')),('Watuawu','Hilir sungai',6.297,13,14,15,'TL231',chipS('Baik','ok')),('Sayo','Hilir sungai',0,16,17,18,'TL231',chipS('Tanpa Q','warn'))]
rows=[]
for n,ar,dt,hi_,ei,qi,sen,stt in S:
    H=[r[hi_] for r in A]; E=[r[ei] for r in A]; Q=[r[qi] for r in A] if qi is not None else [None]
    qv=[x for x in Q if x is not None]
    rows.append([n,ar,f(dt,3),f(sum(H)/30,1),f'{f(min(H),0)} – {f(max(H),0)}',f(sum(E)/30,3),f(sum(qv)/len(qv),2) if qv else '–',f'{f(min(qv),2)} – {f(max(qv),2)}' if qv else '–',spark(H),stt])
awlrTbl=h3('Rekap 7 stasiun AWLR · rata-rata harian November','H dalam cm · El dalam mdpl · Q dalam m³/s')+table([('Stasiun',9,'l'),('Lokasi',13,'l'),('Datum',8,'r'),('H rata',8,'r'),('H min–maks',10,'r'),('El rata',9,'r'),('Q rata',8,'r'),('Q min–maks',12,'r'),('Tren H 30 hari',12,'r'),('Kualitas',11,'l')],rows,980)+note('AWLR Dam memakai Waterpilot FMX21 (Endress+Hauser), 6 stasiun lain TL231. H Pamona negatif karena nol papan di atas muka air, wajar (datum 509,567).')
awlr=sh('2','Data Stasiun AWLR','7 stasiun · muka air &amp; debit')+split(awlrChart,awlrFlags)+awlrTbl

# ================= 3 AWS
K=D['klimNov']
ev=[r[8] for r in K]; evn=[x for x in ev if x is not None]
def kpi(lbl,val,unit,sub):
    return f'<div style="flex:1 1 150px;border:1px solid #E6EAEF;border-radius:8px;padding:12px 14px"><div style="font-size:12px;color:#5A6675">{lbl}</div><div style="font-size:24px;font-weight:600;{MONO};margin-top:2px">{val} <span style="font-size:13px;font-weight:400;color:#5A6675;{SANS}">{unit}</span></div><div style="font-size:12px;color:#5A6675;margin-top:2px">{sub}</div></div>'
Ta=sum(r[0] for r in K)/30
kp='<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:14px">'+kpi('Suhu rata-rata',f(Ta,1),'°C',f'min {f(min(r[2] for r in K),1)} · maks {f(max(r[1] for r in K),1)}')+kpi('Kelembaban',f(sum(r[3] for r in K)/30,1),'%','RH maks 99,9 tiap hari')+kpi('Tekanan',f(sum(r[4] for r in K)/30,1),'hPa','952,9 – 956,1')+kpi('Radiasi matahari',f(sum(r[5] for r in K)/30,1),'W/m²','rata-rata 24 jam')+kpi('Angin',f(sum(r[6] for r in K)/30,2),'m/s','dominan Timur Laut (19/30 hari)')+kpi('Penguapan panci',f(sum(evn)/len(evn),2),'mm/hari',f'{len(evn)}/30 hari ada data')+'</div>'
evb=''
for i,v in enumerate(ev):
    if v is None: evb+=f'<rect x="{cx(i)-8:.1f}" y="16" width="16" height="248" fill="#F3F5F7"></rect><text x="{cx(i):.1f}" y="258" font-size="11" fill="#9A1C12" text-anchor="middle">–</text>'
    else: evb+=f'<rect x="{cx(i)-8:.1f}" y="{264-v/6*248:.1f}" width="16" height="{v/6*248:.1f}" fill="#2E7D4F"><title>{i+1} Nov: {f(v,2)} mm</title></rect>'
avg=sum(evn)/len(evn); ya=264-avg/6*248
evC=h2('Penguapan harian (panci timbang elektronik)',leg([('width:14px;height:10px;background:#2E7D4F','mm/hari'),('width:14px;height:10px;background:#F3F5F7;border:1px solid #DDE2E8','tidak ada data'),('width:14px;border-top:2px dashed #14202E','rata-rata 2,47')]))+svg('Grafik batang penguapan harian AWS Tentena November 2026',yax(0,6,1,unit='mm')+evb+f'<line x1="44" x2="684" y1="{ya:.1f}" y2="{ya:.1f}" stroke="#14202E" stroke-dasharray="5 4"></line>'+XL)
lo,hi=18,40
band='M'+' L'.join(f'{cx(i):.1f} {264-(r[1]-lo)/(hi-lo)*248:.1f}' for i,r in enumerate(K))+' L'+' L'.join(f'{cx(i):.1f} {264-(r[2]-lo)/(hi-lo)*248:.1f}' for i,r in reversed(list(enumerate(K))))+' Z'
tC=h2('Suhu udara harian',leg([('width:14px;height:10px;background:#F6DCC7','min–maks'),('width:14px;height:3px;background:#C2621A','rata-rata')]))+svg('Grafik suhu udara harian minimum, maksimum dan rata-rata AWS Tentena November 2026',yax(18,40,4,unit='°C')+f'<path d="{band}" fill="#F6DCC7"></path><path d="{path([r[0] for r in K],lo,hi)}" fill="none" stroke="#C2621A" stroke-width="2.5" stroke-linejoin="round"></path>'+XL)
aws=sh('3','Data Stasiun AWS','AWS Tentena (Sta. 03) + panci penguapan · rata-rata harian November')+kp+split(evC,tC,1,1)+note('Penguapan kosong 1, 21, 22, 28, 29, 30 Nov. Nilai 4 &amp; 5 Nov sama persis (3,597), perlu dicek. Untuk Neraca Air, hari kosong diisi rata-rata bulanan 2,47 mm/hari.')

# ================= 4 Catatan peralatan
mvRows=[]
for m in D['mv']:
    tg=m['tgl'];
    if tg:
        y,mo,dd=tg.split('-'); tg=f"{int(dd)} {['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'][int(mo)-1]} {y}"
    else: tg=str(m['thn'])
    mvRows.append([m['nama'],tg,m['lama'] or '–',m['baru'],f(m['jarak'],2) if m['jarak'] else '–',f(m['datum'],3) if m['datum'] else '–',(m['kat'] or '–')+(f" · {m['alasan']}" if m['alasan'] else '')])
mvT=h3('Riwayat pindah lokasi','5 kejadian · 4 stasiun')+table([('Stasiun',12,'l'),('Tanggal',10,'l'),('Lokasi lama',22,'l'),('Lokasi baru',22,'l'),('Jarak (km)',8,'r'),('Datum baru',9,'r'),('Alasan',17,'l')],mvRows,980,mono=False)+note('AWLR Meko: jarak pindah tidak tercatat. AWS Tentena: tanggal pindah 2021 tidak tercatat.')
# timeline
YRS=list(range(2015,2027))
mvYear={}
for m in D['mv']: mvYear.setdefault(m['nama'],set()).add(m['thn'])
tl='<div style="overflow-x:auto;margin-top:12px"><table class="t" style="min-width:980px"><thead><tr><th scope="col" style="width:16%;text-align:left">Stasiun</th><th scope="col" style="width:7%;text-align:left">Jenis</th>'+''.join(f'<th scope="col" style="width:5.5%;text-align:center">{y}</th>' for y in YRS)+'<th scope="col" style="width:11%;text-align:left">Status</th></tr></thead><tbody>'
for s in D['st']:
    y0=s['mulai']; y1=s['akhir'] or 2026
    cells=''
    for y in YRS:
        if y0<=y<=y1:
            mv=y in mvYear.get(s['nama'],set())
            col='#B7791F' if mv else ('#9AA5B1' if s['status']!='Aktif' else '#1F6FB2')
            cells+=f'<td style="padding:9px 2px;text-align:center"><span style="display:block;height:12px;border-radius:2px;background:{col}" title="{y}{" · pindah lokasi" if mv else ""}"></span></td>'
        else: cells+='<td style="padding:9px 2px"><br></td>'
    stt=chipS('Aktif','ok') if s['status']=='Aktif' else chipS('Non-aktif','na')
    tl+=f'<tr><th scope="row" style="text-align:left;font-weight:500;{SANS}">{s["nama"]}</th><td style="text-align:left;{SANS}">{s["jenis"]}</td>{cells}<td style="text-align:left">{stt}</td></tr>\n'
tl+='</tbody></table></div>'
tlT=h3('Timeline operasi 18 stasiun',leg([('width:14px;height:10px;background:#1F6FB2','beroperasi'),('width:14px;height:10px;background:#B7791F','tahun pindah lokasi'),('width:14px;height:10px;background:#9AA5B1','non-aktif (2015–2018)')]))+tl
spec=h3('Spesifikasi sensor AWLR')+table([('Model',14,'l'),('Merek',14,'l'),('Range',13,'l'),('Output / supply',15,'l'),('Akurasi',10,'l'),('Inspeksi',9,'l'),('Dipakai di',25,'l')],[
 ['Waterpilot FMX21','Endress+Hauser','0–1 bar (≈ 10,2 m)','4–20 mA · 10,5–35 VDC','–','Okt 2021','AWLR Dam · SN SA01BE01122'],
 ['TL231','OEM China','0–10 m','4–20 mA · 12–32 VDC','0,5% FS','–','Pamona, Meko, Kodina, Tomasa, Watuawu, Sayo']],900,mono=False)+note('TL231: stabilitas ±0,2% FS/tahun (≈ ±2 cm/tahun pada range 10 m), jadi cek nol vs papan duga minimal 1× per tahun.')
# ---- kalibrasi: Drive "Data kalibrasi telemetri" (16 PDF, dibaca 14 Des 2026)
def errc(v):  # error baca % -> warna
    return f'<span style="color:{"#9A1C12" if abs(v)>5 else "#14202E"}">{"+" if v>0 else "−" if v<0 else ""}{f(abs(v),1)}</span>'
def er3(a): return ' / '.join(errc(v) for v in a)
OKc=chipS('Baik','ok'); KOR=chipS('Perlu koreksi','warn'); BAD=chipS('Tidak layak','bad')
calRows=[
 ['19 Okt 2026','Tipping bucket HS TB3-0.2 · SN 92-448 (PE.ARR.AU.01)','ARR Sulewana','BBMKG IV Makassar (lapangan) · Sert.FC-RR/049 A/KBB4/X/2026',f'6,4 mm: koreksi −0,03 mm ({errc(0.47)} %), U 0,12 mm',OKc],
 ['19 Okt 2026','Tipping bucket HS TB3-0.2 · SN 92-216 (PE.ARR.AU.02)','AWS Tentena','BBMKG IV Makassar (lapangan) · Sert.FC-RR/049 B/KBB4/X/2026',f'6,4 mm: koreksi −0,02 mm ({errc(0.31)} %), U 0,12 mm',OKc],
 ['27 Agu 2025','Tipping bucket Texas Electronics TR-525USW · SN 75419-218','tidak tercantum','Lab Kalibrasi BMKG · Sert.LC-RR/484/DIK/IX/2025',f'{er3([-23.1,-28.1,-31.8])} % · koreksi +30,1/+39,1/+46,6 %',KOR],
 ['27 Agu 2025','Tipping bucket Texas Electronics TR-525USW · SN 75416-218','tidak tercantum','Lab Kalibrasi BMKG · Sert.LC-RR/485/DIK/IX/2025',f'{er3([-21.8,-27.1,-31.2])} % · koreksi +27,9/+37,2/+45,3 %',KOR],
 ['5 Sep 2024','Tipping bucket Texas Electronics TR-525USW · SN 75420-218','tidak tercantum','Lab Kalibrasi BMKG · Sert.LC-RR/896/KPI/IX/2024',f'{er3([-18.8,-20.5,-20.5])} % · koreksi +1,80/+1,96/+1,96 mm',KOR],
 ['5 Sep 2024','Tipping bucket Texas Electronics TR-525USW · SN 75421-218','tidak tercantum','Lab Kalibrasi BMKG · Sert.LC-RR/897/KPI/IX/2024',f'{er3([-13.2,-15.6,-18.2])} % · koreksi +1,26/+1,50/+1,74 mm',KOR],
 ['5 Jul 2024','Timbangan panci penguapan HAIWELL RS-EVA-NO1-2 · ID 01 &amp; 02 (6.000 g / 1 g) + 2 anak timbangan 2 kg','AWS Tentena (panci)','UP Metrologi DKI · 2675–2678/-1.821.1.KE.10','koreksi 0–1,0 g / 0–1,5 g, U ±0,88 g · batas unjuk kerja 3,08 / 3,58 g',OKc],
 ['6 Jun 2024','Tipping bucket RS-YL-NO1-5-02 (tanpa SN)','AWS Tentena?','Lab Kalibrasi BMKG · Sert.LC-RR/474/KPI/VI/2024',f'{er3([-14.3,-19.4,-19.7])} % · koreksi +1,45/+1,97/+2,01 mm',KOR],
 ['30 Mei 2024','Pyranometer UICPAL ZTS-300Al-RA-I20','AWS Tentena','Lab Kalibrasi BMKG · SKet.FC-SR/475/KPI/V/2024 (komparasi)',f'alat 718,6 vs standar 643,1 W/m² → {errc(11.74)} %',chipS('Lolos · baca tinggi','warn')],
 ['27 Mei 2024','Termohigrometer BME280 I2C (OEM China)','AWS Tentena','Lab Kalibrasi BMKG · Sert.LC-TR/472/KPI/V/2024','T: koreksi −0,30/−0,16/+0,03 °C, U 0,18 · RH: +0,5/+2,6/+5,6 %RH (39/58/76 %), U 2,8',chipS('T baik · RH koreksi','warn')],
 ['22 Mei 2024','Anemometer XNQ WSS20 + arah angin WDS20','AWS Tentena','Lab Kalibrasi BMKG · Sert.LC-VA/473/KPI/V/2024','kecepatan +0,19/+0,12/−0,04/−0,71 m/s (1,8–11 m/s), U 0,37 · arah ≤ 0,2°, U 0,83°',OKc],
 ['18 Des 2023','Tipping bucket HS TB3-0.2 · SN 92-365','tidak tercantum','Lab Kalibrasi BMKG · Sert.LC-RR/1494/KPI/XII/2023',f'{er3([-5.8,-10.5,-17.2])} % · koreksi +0,59/+1,07/+1,75 mm',KOR],
 ['18 Des 2023','Tipping bucket HS TB3-0.2 · SN 92-328','tidak tercantum','Lab Kalibrasi BMKG · Sert.LC-RR/1495/KPI/XII/2023',f'{er3([-10.3,-8.6,-9.4])} % · koreksi +1,04/+0,88/+0,96 mm',KOR],
 ['25 Sep 2023','Ombrometer analog ×6 (no. 1, 2, 3, 4, 6, 6)','tidak tercantum','PT Digital Akurasi Sistem · S.DAS 23.091112–17',f'Ø corong 11,3 → 11,04–11,16 cm (luas {errc(-2.5)} s/d {errc(-4.6)} %) · gelas ukur baca +1 %',KOR],
 ['28 Agu 2023','Tipping bucket RD-RG-S-0.2-02 · SN 2022090502','tidak tercantum','Lab Kalibrasi BMKG · Sert.LC-RR/968/KPI/VIII/2023',f'{er3([2.7,57.3,49.4])} % · koreksi −0,27/−5,83/−4,99 mm',BAD]]
calT=h3('Riwayat kalibrasi · 16 sertifikat','error baca tipping bucket pada intensitas 50 / 100 / 150 mm/jam · merah = lebih dari ±5 %')+table([('Tgl kalibrasi',8,'l'),('Alat · tipe / SN',21,'l'),('Lokasi',10,'l'),('Lab · no. sertifikat',21,'l'),('Hasil',27,'l'),('Status',13,'l')],calRows,1040,mono=False)+\
 note('Error baca = (penunjukan − nilai benar) / nilai benar; nilai benar = penunjukan + koreksi. Negatif = alat mencatat lebih kecil dari hujan sebenarnya. Sertifikat lab (2023–2025) tidak mencantumkan lokasi stasiun, hanya SN. Tipping bucket RS-YL masuk order 093 bersama sensor AWS, jadi kemungkinan milik AWS Tentena. Ombrometer no. 6 tercetak di 2 sertifikat (091116 &amp; 091117), kemungkinan salah tulis no. 5.')
calS=h3('Status kalibrasi per kelompok alat','per 14 Des 2026')+table([('Peralatan',18,'l'),('Kalibrasi terakhir',13,'l'),('Umur',10,'l'),('Status',14,'l'),('Catatan',45,'l')],[
 ['AWLR Dam (FMX21)','Okt 2021 (inspeksi)','&gt; 5 tahun',chipS('Lewat','bad'),'Dari sertifikat sensor; tidak ada sertifikat baru di folder kalibrasi.'],
 ['AWLR TL231 (6 sta)','–','–',chipS('Belum ada data','na'),'Tidak ada sertifikat di folder. Prioritas cek nol vs papan duga: Meko (H datar), Tomasa.'],
 ['AWLR (debit / rating curve)','–','–',chipS('Belum ada data','na'),'Tomasa Q hampir konstan, Sayo belum punya rating curve.'],
 ['ARR tipping bucket','19 Okt 2026 (2 unit)','2 bulan',chipS('Sebagian','warn'),'Sulewana &amp; AWS Tentena baik (≤ 0,5 %). 8 unit lain terakhir dikalibrasi 2023–2025, error −6 s/d −32 %; SN belum dipetakan ke stasiun.'],
 ['Ombrometer (6 unit)','25 Sep 2023','3,2 tahun',chipS('Perlu ulang','warn'),'Luas corong 2,5–4,6 % lebih kecil dari nominal 11,3 cm.'],
 ['AWS Tentena (T/RH, angin, radiasi)','22–30 Mei 2024','2,6 tahun',chipS('Perlu ulang','warn'),'RH baca 5,6 %RH lebih rendah di 76 %RH; pyranometer baca 11,7 % lebih tinggi dari standar.'],
 ['Panci penguapan (timbangan)','5 Jul 2024','2,4 tahun',chipS('Perlu ulang','warn'),'2 timbangan 6 kg, U ±0,88 g; baik saat dikalibrasi.']],900,mono=False)
calF='<div style="display:flex;flex-direction:column;gap:12px;margin-top:14px">'+\
 flag('bad','Tipping bucket Texas TR-525USW baca rendah 13–32 %','4 unit, makin besar di intensitas tinggi (2025: −23 s/d −32 %). TR-525USW umumnya 0,01 inci (0,254 mm) per tip; kalau logger di-set 0,2 mm/tip, hasilnya −21 %. Cek setting mm/tip di logger stasiun yang memakai seri ini.')+\
 flag('bad','RD-RG-S (SN 2022090502) baca tinggi +49–57 %','Pada intensitas ≥ 100 mm/jam. Tidak layak dipakai tanpa perbaikan atau penggantian.')+\
 flag('warn','Pyranometer +11,7 % dari standar','Ikut menjelaskan radiasi AWS 2023–2025 yang tinggi (Mar 2025 rata harian 1.050 W/m²). Surat keterangan menyatakan masih memenuhi syarat teknis.')+\
 flag('info','Interval kalibrasi','Sensor AWS, panci penguapan &amp; ombrometer terakhir 2023–2024, umur 2,4–3,2 tahun. Jadwalkan ulang bersama kalibrasi lapangan BBMKG IV berikutnya.')+'</div>'
cal=h3('Kalibrasi peralatan','sumber: Drive "Data kalibrasi telemetri" (BMKG, BBMKG IV, UP Metrologi DKI, PT DAS)')+calF+calS+calT
alat=sh('4','Catatan Peralatan','sumber: Data Histori Stasiun Telemetri Poso, 2 Des 2026 · sertifikat kalibrasi 2023–2026')+mvT+tlT+spec+cal
import common as _c; _c.ALAT={'mv':mvT,'spec':spec,'calF':calF,'calS':calS,'calT':calT}

subnav='<nav aria-label="Bagian halaman" style="display:flex;flex-wrap:wrap;gap:8px">'+''.join(f'<a href="#{i}" style="display:inline-flex;align-items:center;min-height:40px;padding:0 14px;border:1px solid #C9D1DA;border-radius:20px;background:#fff;color:#14202E;text-decoration:none;font-size:13px;font-weight:500">{t}</a>' for i,t in [('arr','1 · ARR'),('awlr','2 · AWLR'),('aws','3 · AWS'),('alat','4 · Catatan Peralatan')])+'</nav>'
status='<div style="display:flex;align-items:center;gap:10px;background:#FBF3E4;border:1px solid #E8CFA0;color:#6B4410;padding:10px 14px;border-radius:8px;font-size:14px"><span style="width:10px;height:10px;border-radius:50%;background:#B7791F"></span><b>3 catatan kualitas data</b><span>AWLR Meko, Tomasa · penguapan 24/30 hari</span></div>'
body='\n'.join([head('Data Telemetri','Realisasi November 2026 · 7 ARR · 7 AWLR · 1 AWS + panci penguapan · 16 stasiun aktif',status),subnav,
 sec('arr',arr),sec('awlr',awlr),sec('aws',aws),sec('alat',alat)])
script='''class Component extends DCLogic {
  renderVals() { return {}; }
}'''
if SITE:
    import tele_site
    body=tele_site.build(alat); script=tele_site.SCRIPT
open(_os.path.join(SRC,'_design')+'/DataTelemetri.dc.html','w').write(page('Data Telemetri',body,script,h=3300,act='DataTelemetri'))
print('ok')
