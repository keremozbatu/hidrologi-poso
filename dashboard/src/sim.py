import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
import sys,json,calendar;sys.path.insert(0,SRC)
from common import *
D=json.load(open(SRC_D+'/data.json'))
SANS="font-family:'IBM Plex Sans',sans-serif"
def f(v,d=1):
    if v is None: return '–'
    return f'{v:,.{d}f}'.replace(',','X').replace('.',',').replace('X','.')
def chipS(t,kind):
    c={'ok':('#E7F3EC','#1E5C38'),'bad':('#FBE9E7','#9A1C12'),'warn':('#FBF3E4','#6B4410'),'info':('#E3EEF8','#174F80'),'na':('#EEF1F4','#3D4A59')}[kind]
    return f'<span style="display:inline-block;padding:2px 8px;border-radius:10px;font-size:12px;font-weight:600;background:{c[0]};color:{c[1]};white-space:nowrap">{t}</span>'
CUR=D['curve']
def S(el):
    for (e0,s0),(e1,s1) in zip(CUR,CUR[1:]):
        if el<=e1: return s0+(el-e0)/(e1-e0)*(s1-s0)
    return CUR[-1][1]
BL=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
# ---------- 1. year elevation chart (viewBox 700x300; x 44..684 for 365 days; y 508.5..512.5)
sim=D['sim']
LO,HI=508.5,512.5
ty=lambda v:16+(HI-v)/(HI-LO)*248
tx=lambda i:44+i*640/364
real=[(i,r[3]) for i,r in enumerate(sim) if r[4]=='REAL']
plan=[(i,r[3]) for i,r in enumerate(sim) if r[4]!='REAL']
pR=' '.join(('M' if k==0 else 'L')+f'{tx(i):.1f} {ty(v):.1f}' for k,(i,v) in enumerate(real))
pP=f'M{tx(real[-1][0]):.1f} {ty(real[-1][1]):.1f} '+' '.join(f'L{tx(i):.1f} {ty(v):.1f}' for i,v in plan)
grid='<g stroke="#E6EAEF">'+''.join(f'<line x1="44" x2="684" y1="{ty(v):.1f}" y2="{ty(v):.1f}"></line>' for v in (509,510,511,512))+'</g><g font-size="12" fill="#5A6675" text-anchor="end">'+''.join(f'<text x="38" y="{ty(v)+4:.1f}">{v}</text>' for v in (509,510,511,512))+'</g>'
mstart=[sum(calendar.monthrange(2026,m)[1] for m in range(1,k)) for k in range(1,13)]
xl='<g font-size="12" fill="#5A6675" text-anchor="middle">'+''.join(f'<text x="{tx(mstart[k]+calendar.monthrange(2026,k+1)[1]/2):.1f}" y="290">{BL[k]}</text>' for k in range(12))+'</g><g stroke="#E6EAEF">'+''.join(f'<line x1="{tx(mstart[k]):.1f}" x2="{tx(mstart[k]):.1f}" y1="264" y2="270"></line>' for k in range(1,12))+'</g>'
dots=''
for k,e in enumerate(D['ece']):
    i=mstart[k]+calendar.monthrange(2026,k+1)[1]-1
    dots+=f'<circle cx="{tx(i):.1f}" cy="{ty(e["elEnd"]):.1f}" r="4" fill="#fff" stroke="#14202E" stroke-width="1.5"><title>Akhir {BL[k]}: {f(e["elEnd"],3)} mdpl</title></circle>'
mx=max(real,key=lambda t:t[1]); mn=min(real,key=lambda t:t[1])
elChart=h2('Elevasi Danau Poso 2026 · realisasi &amp; rencana ECE',leg([('width:14px;height:3px;background:#1F6FB2','Realisasi s.d. 13 Des'),('width:14px;border-top:2px dashed #1F6FB2','Rencana ECE 14–31 Des'),('width:10px;height:10px;border-radius:50%;border:1.5px solid #14202E;background:#fff','akhir bulan'),('width:14px;height:10px;background:#E7F3EC','rentang operasi')]))+f'''
<svg role="img" aria-label="Grafik elevasi harian Danau Poso 2026, realisasi dan rencana ECE" viewBox="0 0 700 300" style="width:100%;height:auto;margin-top:12px;font-family:'IBM Plex Mono',monospace">
<rect x="44" y="{ty(512.2):.1f}" width="640" height="{ty(510.1)-ty(512.2):.1f}" fill="#E7F3EC"></rect>
{grid}
<line x1="44" x2="684" y1="{ty(512.2):.1f}" y2="{ty(512.2):.1f}" stroke="#B42318" stroke-dasharray="5 4" stroke-width="1.5"></line>
<line x1="44" x2="684" y1="{ty(510.1):.1f}" y2="{ty(510.1):.1f}" stroke="#B42318" stroke-dasharray="5 4" stroke-width="1.5"></line>
<text x="50" y="{ty(512.2)-5:.1f}" font-size="11" fill="#9A1C12">Batas atas 512,20</text>
<text x="50" y="{ty(510.1)+14:.1f}" font-size="11" fill="#9A1C12">WLO 510,10</text>
<path d="{pR}" fill="none" stroke="#1F6FB2" stroke-width="2.5" stroke-linejoin="round"></path>
<path d="{pP}" fill="none" stroke="#1F6FB2" stroke-width="2.5" stroke-dasharray="5 4"></path>
{dots}
<text x="{tx(mx[0]):.1f}" y="{ty(mx[1])-10:.1f}" font-size="12" fill="#14202E" text-anchor="middle">maks {f(mx[1],2)}</text>
<text x="{tx(mn[0]):.1f}" y="{ty(mn[1])+20:.1f}" font-size="12" fill="#14202E" text-anchor="middle">min {f(mn[1],2)}</text>
{xl}
<text x="690" y="12" font-size="11" fill="#5A6675" text-anchor="end">mdpl</text>
</svg>'''
# ---------- 2. monthly flow chart
qy=lambda v:180-v/300*164
gw=640/12
fb=''
for k,e in enumerate(D['ece']):
    x0=44+k*gw+6
    fb+=f'<rect x="{x0:.1f}" y="{qy(e["inPlan"]):.1f}" width="12" height="{180-qy(e["inPlan"]):.1f}" fill="#fff" stroke="#5B8DB8" stroke-width="1.5"><title>{BL[k]} inflow rencana {f(e["inPlan"])}</title></rect>'
    fb+=f'<rect x="{x0+13:.1f}" y="{qy(e["inReal"]):.1f}" width="12" height="{180-qy(e["inReal"]):.1f}" fill="#1F6FB2"><title>{BL[k]} inflow realisasi {f(e["inReal"])}</title></rect>'
    rows=[r for r in D['base'] if r[0].startswith(f'2026-{k+1:02d}')]
    oa=sum(r[3] for r in rows)/len(rows)
    fb+=f'<rect x="{x0+26:.1f}" y="{qy(oa):.1f}" width="12" height="{180-qy(oa):.1f}" fill="#C2621A"><title>{BL[k]} outflow realisasi {f(oa)}</title></rect>'
    fb+=f'<line x1="{x0-2:.1f}" x2="{x0+40:.1f}" y1="{qy(e["turb"]):.1f}" y2="{qy(e["turb"]):.1f}" stroke="#14202E" stroke-width="2.5"></line>'
fg='<g stroke="#E6EAEF">'+''.join(f'<line x1="44" x2="684" y1="{qy(v):.1f}" y2="{qy(v):.1f}"></line>' for v in (0,100,200,300))+'</g><g font-size="12" fill="#5A6675" text-anchor="end">'+''.join(f'<text x="38" y="{qy(v)+4:.1f}">{v}</text>' for v in (0,100,200,300))+'</g>'
fl='<g font-size="12" fill="#5A6675" text-anchor="middle">'+''.join(f'<text x="{44+(k+.5)*gw:.1f}" y="200">{BL[k]}</text>' for k in range(12))+'</g>'
flowChart=h2('Inflow &amp; outflow bulanan vs kebutuhan ECE',leg([('width:10px;height:10px;border:1.5px solid #5B8DB8;background:#fff','Inflow rencana (kering)'),('width:10px;height:10px;background:#1F6FB2','Inflow realisasi'),('width:10px;height:10px;background:#C2621A','Outflow realisasi'),('width:14px;height:3px;background:#14202E','Q turbin ECE')])).replace('font-size:16px','font-size:15px;margin-top:10px')+f'''
<svg role="img" aria-label="Grafik batang inflow rencana, inflow realisasi, outflow realisasi dan debit turbin ECE per bulan 2026" viewBox="0 0 700 208" style="width:100%;height:auto;margin-top:10px;font-family:'IBM Plex Mono',monospace">
{fg}{fb}{fl}<text x="690" y="12" font-size="11" fill="#5A6675" text-anchor="end">m³/s</text>
</svg>
<p style="margin:6px 0 0;font-size:12px;color:#5A6675;line-height:1.5">Des: inflow &amp; outflow realisasi = rata-rata 1–13 Des. Inflow = net inflow hasil balik neraca (ΔS/Δt + outflow), evaporasi sudah termasuk.</p>'''
if SITE:
    qy=lambda v:184-v/300*168
    fb=''
    for k,e in enumerate(D['ece']):
        x0=44+k*gw+5; op=' opacity="0.55"' if k==11 else ''
        rows=[r for r in D['base'] if r[0].startswith(f'2026-{k+1:02d}')]
        oa=sum(r[3] for r in rows)/len(rows)
        for j,(v,fill,stroke,nm) in enumerate([(e['inPlan'],'#fff','#5B8DB8','inflow rencana'),(e['inReal'],'#1F6FB2','none','inflow realisasi'),(oa,'#C2621A','none','outflow realisasi')]):
            st=f' stroke="{stroke}" stroke-width="1.5"' if stroke!='none' else ''
            fb+=f'<rect x="{x0+j*14.5:.1f}" y="{qy(v):.1f}" width="13" height="{max(184-qy(v),0.5):.1f}" rx="2" fill="{fill}"{st}{op}><title>{BL[k]} {nm} {f(v)} m³/s</title></rect>'
    fg='<g stroke="#EEF1F4">'+''.join(f'<line x1="44" x2="684" y1="{qy(v):.1f}" y2="{qy(v):.1f}"></line>' for v in (50,150,250))+'</g><g stroke="#DDE2E8">'+''.join(f'<line x1="44" x2="684" y1="{qy(v):.1f}" y2="{qy(v):.1f}"></line>' for v in (100,200,300))+'</g><line x1="44" x2="684" y1="184" y2="184" stroke="#8A96A3"></line><g font-size="12" fill="#5A6675" text-anchor="end">'+''.join(f'<text x="38" y="{qy(v)+4:.1f}">{v}</text>' for v in (0,100,200,300))+'</g>'
    fl='<g font-size="12" fill="#5A6675" text-anchor="middle">'+''.join(f'<text x="{44+(k+.5)*gw:.1f}" y="204">{BL[k]}{"*" if k==11 else ""}</text>' for k in range(12))+'</g>'
    flowChart='<div style="border-top:1px solid #E6EAEF;margin-top:18px;padding-top:18px">'+h2('Inflow &amp; outflow bulanan 2026',leg([('width:10px;height:10px;border:1.5px solid #5B8DB8;background:#fff;border-radius:2px','Inflow rencana (kering)'),('width:10px;height:10px;background:#1F6FB2;border-radius:2px','Inflow realisasi'),('width:10px;height:10px;background:#C2621A;border-radius:2px','Outflow realisasi')]))+f'''
<svg role="img" aria-label="Grafik batang inflow rencana, inflow realisasi dan outflow realisasi per bulan 2026" viewBox="0 0 700 212" style="width:100%;height:auto;margin-top:10px;font-family:'IBM Plex Mono',monospace">
{fg}{fb}{fl}<text x="690" y="12" font-size="11" fill="#5A6675" text-anchor="end">m³/s</text>
</svg>
<p style="margin:6px 0 0;font-size:12px;color:#5A6675;line-height:1.5">* Des = rata-rata 1–13 Des (batang pudar). Inflow = net inflow hasil balik neraca (ΔS/Δt + outflow), evaporasi sudah termasuk.</p></div>'''
# ---------- 3. right panel: what-if 14–31 Des (mini chart 1 Nov – 31 Des)
nd=[r for r in sim if r[0]>='2026-11-01']
real2=[r[3] for r in nd if r[4]=='REAL']
mLO,mHI=508.8,511.2
my=lambda v:12+(mHI-v)/(mHI-mLO)*170
mx_=lambda i:40+i*280/60
pReal2=' '.join(('M' if i==0 else 'L')+f'{mx_(i):.1f} {my(v):.1f}' for i,v in enumerate(real2))
ece2=f'M{mx_(len(real2)-1):.1f} {my(real2[-1]):.1f} '+' '.join(f'L{mx_(len(real2)+j):.1f} {my(r[3]):.1f}' for j,r in enumerate([r for r in nd if r[4]!="REAL"]))
mg='<g stroke="#E6EAEF">'+''.join(f'<line x1="40" x2="320" y1="{my(v):.1f}" y2="{my(v):.1f}"></line>' for v in (509,509.5,510,510.5,511))+'</g><g font-size="9" fill="#5A6675" text-anchor="end">'+''.join(f'<text x="35" y="{my(v)+4:.1f}">{f(v,1)}</text>' for v in (509,509.5,510,510.5,511))+'</g>'
def slider(i,lbl,val,unit,mn,mxv,step,h,lo,hi):
    return f'''<div>
<div style="display:flex;justify-content:space-between;font-size:13px"><label for="{i}" style="font-weight:600">{lbl}</label><span style="{MONO}">{val} {unit}</span></div>
<input id="{i}" type="range" min="{mn}" max="{mxv}" step="{step}" value="{val}" onChange="{h}" style="width:100%;accent-color:#1F6FB2;height:28px;margin:4px 0 0">
<div style="display:flex;justify-content:space-between;font-size:11px;color:#5A6675"><span>{lo}</span><span>{hi}</span></div>
</div>'''
def kp(lbl,val,unit,sub,vc='#14202E'):
    return f'<div style="border:1px solid #E6EAEF;border-radius:8px;padding:10px 12px"><div style="font-size:12px;color:#5A6675">{lbl}</div><div style="{MONO};font-size:20px;font-weight:500;margin-top:2px;color:{vc}">{val}<span style="font-size:12px;color:#5A6675"> {unit}</span></div><div style="font-size:12px;color:#5A6675">{sub}</div></div>'
btn='min-height:40px;border-radius:8px;border:1px solid {{p.bd}};background:{{p.bg}};color:{{p.fg}};font:inherit;font-size:12px;cursor:pointer;line-height:1.2;padding:4px 6px'
right=h2('Simulasi 14–31 Des','<span style="font-size:12px;color:#5A6675">18 hari · mulai El 509,577</span>')+f'''
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px">
<sc-for list="{{{{presets}}}}" as="p" hint-placeholder-count="3">
<button type="button" onClick="{{{{p.pick}}}}" style="{btn}"><b>{{{{p.id}}}}</b><br><span style="font-size:11px">{{{{p.lbl}}}}</span></button>
</sc-for>
</div>
'''+slider('qin','Inflow rata-rata','{{qin}}','m³/s',50,300,1,'{{onIn}}','50','300')+slider('qout','Outflow (turbin)','{{qout}}','m³/s',0,200,1,'{{onOut}}','0','200 (± 3 unit)')+f'''
<svg role="img" aria-label="Grafik elevasi 1 November sampai 31 Desember dengan hasil simulasi" viewBox="0 0 330 205" style="width:100%;height:auto;font-family:'IBM Plex Mono',monospace">
{mg}
<line x1="40" x2="320" y1="{my(510.1):.1f}" y2="{my(510.1):.1f}" stroke="#B42318" stroke-dasharray="5 4" stroke-width="1.5"></line>
<text x="44" y="{my(510.1)-5:.1f}" font-size="9" fill="#9A1C12">WLO 510,10</text>
<line x1="{mx_(len(real2)-0.5):.1f}" x2="{mx_(len(real2)-0.5):.1f}" y1="12" y2="182" stroke="#C9D1DA"></line>
<path d="{pReal2}" fill="none" stroke="#1F6FB2" stroke-width="2.5" stroke-linejoin="round"></path>
<path d="{ece2}" fill="none" stroke="#5A6675" stroke-width="1.5" stroke-dasharray="3 3"></path>
<path d="{{{{m.path}}}}" fill="none" stroke="#C2621A" stroke-width="2.5" stroke-linejoin="round"></path>
<g font-size="9" fill="#5A6675" text-anchor="middle"><text x="{mx_(0):.1f}" y="198">1 Nov</text><text x="{mx_(30):.1f}" y="198">1 Des</text><text x="{mx_(60):.1f}" y="198" text-anchor="end">31 Des</text></g>
</svg>
'''+leg([('width:14px;height:3px;background:#1F6FB2','realisasi'),('width:14px;border-top:2px dashed #5A6675','rencana ECE'),('width:14px;height:3px;background:#C2621A','simulasi')])+f'''
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px">
{kp('Elevasi 31 Des','{{m.el}}','mdpl','{{m.gap}}','{{m.elC}}')}
{kp('Energi Desember','{{m.gwh}}','GWh','capaian ECE {{m.pct}}% dari 165','{{m.pctC}}')}
</div>
<div style="font-size:12px;color:#5A6675;line-height:1.55;border-top:1px solid #E6EAEF;padding-top:10px">{{{{m.req}}}}<br>Dihitung dari kurva tampungan gabungan (danau + lokal), energi = outflow ÷ 27,04 (m³/s per GWh/hari). Realisasi 1–13 Des 31,9 GWh.</div>'''
# ---------- 4. monthly table
rowsT=[];prev=511.502
tE=tR=0
for k,e in enumerate(D['ece']):
    p=D['prod'][k]
    rows=[r for r in D['base'] if r[0].startswith(f'2026-{k+1:02d}')]
    oa=sum(r[3] for r in rows)/len(rows)
    dS=(S(e['elEnd'])-S(prev))/1e6
    pct=p['real']/p['plan']*100
    dec=k==11
    if dec: stat=chipS('Berjalan','info')
    elif e['elEnd']<510.1: stat=chipS('Di bawah WLO','bad')
    elif e['elEnd']>512.2: stat=chipS('Di atas batas','warn')
    else: stat=chipS('Normal','ok')
    pc=chipS(f(pct,0)+'%','ok' if pct>=95 else ('warn' if pct>=80 else 'bad'))
    elc='#B42318' if e['elEnd']<510.1 else '#14202E'
    rowsT.append(f'<tr><th scope="row" style="text-align:left;font-weight:500;{SANS}">{BL[k]}{"*" if dec else ""}</th><td>{e["ece"]}</td><td>{f(p["real"])}</td><td style="text-align:left;{SANS}">{pc}</td><td>{f(e["turb"])}</td><td>{f(e["inPlan"],0)}</td><td>{f(e["inReal"])}</td><td>{f(oa)}</td><td>{"+" if dS>=0 else "−"}{f(abs(dS),1)}</td><td style="color:{elc}">{f(e["elEnd"],3)}{"*" if dec else ""}</td><td style="color:{"#2E7D4F" if e["dEl"]>=0 else "#B42318"}">{"+" if e["dEl"]>=0 else "−"}{f(abs(e["dEl"]),2)}</td><td style="text-align:left;{SANS}">{stat}</td></tr>')
    prev=e['elEnd']
tot=sum(e['ece'] for e in D['ece']); totR=sum(p['real'] for p in D['prod'])
dSy=(S(D['ece'][-1]['elEnd'])-S(511.502))/1e6
def kpi(lbl,val,unit,sub,vc='#14202E'):
    return f'<div style="border:1px solid #E6EAEF;border-radius:8px;padding:12px 14px"><div style="font-size:12px;color:#5A6675;font-weight:500">{lbl}</div><div style="{MONO};font-size:22px;font-weight:500;margin-top:4px;color:{vc}">{val}<span style="font-size:12px;color:#5A6675"> {unit}</span></div><div style="font-size:12px;color:#5A6675">{sub}</div></div>'
TH=lambda t,w,a='r':f'<th scope="col" style="width:{w}%;{"text-align:left" if a=="l" else ""}">{t}</th>'
bot=h2('Neraca air bulanan 2026 · ECE skenario KERING','<span style="font-size:12px;color:#5A6675">sumber: 01. Analisa Hidrologi Base, sheet ECE &amp; Perbandingan ECE</span>')+f'''
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin-top:12px">
{kpi('ECE 2026','1.669','GWh','rata-rata 139,1 GWh/bulan')}
{kpi('Realisasi Jan–Nov','1.458,0','GWh','96,9% dari ECE Jan–Nov 1.504')}
{kpi('Inflow realisasi rata-rata','101,6','m³/s','rencana kering 109,5 m³/s')}
{kpi('ΔS 31 Des 2025 → 31 Des','−'+f(abs(dSy),0),'juta m³','511,502 → 509,652 mdpl (rencana)','#B42318')}
</div>
<div style="overflow-x:auto;margin-top:14px">
<table class="t" style="min-width:1040px">
<thead><tr>{TH('Bulan',6,'l')}{TH('ECE (GWh)',7)}{TH('Realisasi (GWh)',9)}{TH('Capaian',8,'l')}{TH('Q turbin ECE (m³/s)',10)}{TH('Inflow rencana (m³/s)',9)}{TH('Inflow realisasi (m³/s)',9)}{TH('Outflow realisasi (m³/s)',9)}{TH('ΔS (juta m³)',8)}{TH('El akhir (mdpl)',9)}{TH('ΔEl (cm/hari)',8)}{TH('Status',8,'l')}</tr></thead>
<tbody style="{MONO}">
{chr(10).join(rowsT)}
</tbody>
<tfoot style="{MONO}"><tr><th scope="row" style="text-align:left;{SANS}">2026</th><td>{f(tot,0)}</td><td>{f(totR)}</td><td style="text-align:left;{SANS}">{chipS(f(totR/tot*100,1)+'%','warn')}</td><td>{f(123.744)}</td><td>{f(109.5)}</td><td>{f(101.562)}</td><td>–</td><td>−{f(abs(dSy),1)}</td><td>{f(509.652,3)}</td><td>−{f(0.505,2)}</td><td><br></td></tr></tfoot>
</table>
</div>
<p style="margin:10px 0 0;font-size:12px;color:#5A6675;line-height:1.55">* Desember: realisasi 1–13 Des, elevasi akhir = rencana ECE (inflow 161, outflow 143,9 m³/s). ΔS dihitung dari kurva tampungan gabungan. Sep–Nov outflow realisasi jauh di bawah Q turbin ECE karena elevasi di bawah WLO, capaian Nov 57%.</p>'''
status='<div style="display:flex;align-items:center;gap:10px;background:#FBE9E7;border:1px solid #F1B8B0;color:#9A1C12;padding:10px 14px;border-radius:8px;font-size:14px"><span style="width:10px;height:10px;border-radius:50%;background:#B42318"></span><b>El 13 Des 509,577</b><span>52 cm di bawah WLO · rencana ECE tidak kembali ke WLO s.d. 31 Des</span></div>'
if SITE:
    import re as _re
    right,_n=_re.subn(r'\n<div style="font-size:12px;color:#5A6675;line-height:1.55;border-top:1px solid #E6EAEF;padding-top:10px">\{\{m\.req\}\}<br>Dihitung dari[^\n]*?</div>','',right)
    assert _n==1
body=head('Neraca Air Danau Poso','ECE 2026 PLN UIP3B Sulawesi – PT Poso Energy · skenario KERING · realisasi s.d. 13 Des, rencana 14–31 Des',status)+'\n'+top(elChart+flowChart,right)+'\n'+bottom(bot)
CURJS=json.dumps(CUR)
script='''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { qin: 161, qout: 144 }; }
  renderVals() {
    const { qin, qout } = this.state;
    const C = ''' + CURJS + ''';
    const S = (el) => { for (let k = 1; k < C.length; k++) if (el <= C[k][0] || k === C.length - 1) return C[k - 1][1] + (el - C[k - 1][0]) / (C[k][0] - C[k - 1][0]) * (C[k][1] - C[k - 1][1]); };
    const E = (s) => { for (let k = 1; k < C.length; k++) if (s <= C[k][1] || k === C.length - 1) return C[k - 1][0] + (s - C[k - 1][1]) / (C[k][1] - C[k - 1][1]) * (C[k][0] - C[k - 1][0]); };
    const f = (v, d) => v.toFixed(d).replace('.', ',');
    const EL0 = 509.577, ND = 18, WLO = 510.1;
    const my = (v) => 12 + (511.2 - Math.max(508.8, Math.min(511.2, v))) / 2.4 * 170, mx = (i) => 40 + i * 280 / 60;
    let s = S(EL0), el = EL0, p = 'M' + mx(42).toFixed(1) + ' ' + my(EL0).toFixed(1);
    for (let d = 1; d <= ND; d++) { s += (qin - qout) * 86400; el = E(s); p += ' L' + mx(42 + d).toFixed(1) + ' ' + my(el).toFixed(1); }
    const gwh = 31.901 + qout * ND / 27.04, pct = gwh / 165 * 100;
    const need = (S(WLO) - S(EL0)) / (ND * 86400), qreq = qin - need;
    const gap = (el - WLO) * 100;
    const mk = (id, lbl, a, b) => { const on = qin === a && qout === b; return { id, lbl, pick: () => this.setState({ qin: a, qout: b }), bg: on ? '#1F6FB2' : '#fff', fg: on ? '#fff' : '#14202E', bd: on ? '#1F6FB2' : '#C9D1DA' }; };
    const reqQ = Math.max(0, Math.floor(161 - need));
    return {
      qin, qout,
      onIn: (e) => this.setState({ qin: parseInt(e.target.value, 10) }),
      onOut: (e) => this.setState({ qout: parseInt(e.target.value, 10) }),
      presets: [mk('ECE', 'out 144', 161, 144), mk('Tahan', 'out = in', 161, 161), mk('Ke WLO', 'out ' + reqQ, 161, reqQ)],
      m: {
        path: p, el: f(el, 3), elC: el < WLO ? '#B42318' : '#2E7D4F',
        gap: (gap >= 0 ? '+' : '−') + f(Math.abs(gap), 1) + ' cm terhadap WLO',
        gwh: f(gwh, 1), pct: f(pct, 0), pctC: pct >= 95 ? '#2E7D4F' : '#B42318',
        req: qreq > 0 ? 'Agar El 31 Des ≥ WLO 510,10: outflow maks ' + f(qreq, 1) + ' m³/s (inflow ' + qin + ').' : 'Inflow ' + qin + ' m³/s tidak cukup untuk mencapai WLO 510,10 s.d. 31 Des, walau outflow 0.'
      }
    };
  }
}'''
if SITE:
    import sim_site
    body=sim_site.build(); script=sim_site.SCRIPT
open(_os.path.join(SRC,'_design')+'/Simulasi.dc.html','w').write(page('Neraca Air Danau Poso',body,script,h=1600,act='Simulasi'))
print('ok', f(dSy,1))
