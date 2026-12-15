import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
# site-only Data Telemetri: filter tahun + bulan, data bulanan dari Drive "Laporan Bulanan Hidrologi PLTA Poso" (2023-01 .. 2026-11)
import json,statistics as S,collections
from common import *
GEN=SRC_D+'/'
SANS="font-family:'IBM Plex Sans',sans-serif"
R=json.load(open(GEN+'tele.json'))
D=json.load(open(GEN+'data.json'))
BLN=['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember']
def f(v,d=1):
    if v is None: return '–'
    return f'{v:,.{d}f}'.replace(',','X').replace('.',',').replace('X','.')
def rd(a,d):
    return None if a is None else [None if x is None else round(x,d) for x in a]
def nn(a): return [x for x in a if x is not None]
LOK={'Dam':'Hilir · bendungan','Pamona':'Outlet danau','Meko':'Catchment danau','Kodina':'Catchment danau','Tomasa':'Hilir sungai','Watuawu':'Hilir sungai','Sayo':'Hilir sungai'}
DREF={s['nama'].replace('AWLR ',''):s['datum'] for s in D['st'] if s['jenis']=='AWLR'}
DREF['Dam']=495.5
CHORD=['Tentena','Salukaia','Panjo','Mayasari','Tindoli','Sulewana','Pandiri']
def note(t): return f'<p style="margin:10px 0 0;font-size:12px;color:#5A6675;line-height:1.55">{t}</p>'
def flag(k,b,t): return {'k':k,'b':b,'t':t}
def runlen(a):
    best=0;cur=0;prev=object()
    for x in a:
        if x is not None and x==prev: cur+=1
        else: cur=1 if x is not None else 0
        prev=x; best=max(best,cur)
    return best

out={}
for key in sorted(R['CH']):
    y,m=map(int,key.split('-')); lbl=f'{BLN[m-1]} {y}'
    ch=R['CH'][key]; lv=R['LV'][key]['st']; kl=R['KL'][key]
    n=len(ch['ca'] or next(iter(ch['st'].values())))
    # ---------- ARR
    st=[s for s in CHORD if s in ch['st']]
    fa=[]
    miss={s:sum(x is None for x in ch['st'][s]) for s in st}
    mm=[f'{s} {v}' for s,v in miss.items() if v]
    if mm: fa.append(flag('warn','Data hujan kosong',', '.join(mm)+' hari (dari '+str(n)+').'))
    else: fa.append(flag('ok','Data lengkap',f'{n}/{n} hari di {len(st)} stasiun, tidak ada nilai kosong.'))
    if 'Sulewana' not in st: fa.append(flag('info','Sulewana belum masuk rekap','Rekap 2023 hanya 6 stasiun; Mayasari tercatat sebagai MAYOA (lokasi lama).'))
    for i,a in enumerate(st):
        for b in st[i+1:]:
            va,vb=ch['st'][a],ch['st'][b]
            pr=[(p,q) for p,q in zip(va,vb) if p is not None and q is not None and (p>0 or q>0)]
            if len(pr)>=5 and sum(p==q for p,q in pr)>=0.8*len(pr):
                fa.append(flag('bad',f'{a} identik dengan {b}',f'{sum(p==q for p,q in pr)}/{len(pr)} hari hujan nilainya sama persis. Dugaan salin data.'))
    oth=lambda s:[sum(nn(ch['st'][t])) for t in st if t!=s]
    for s in st:
        v=nn(ch['st'][s])
        if v and sum(v)==0 and oth(s) and S.mean(oth(s))>30: fa.append(flag('bad',f'{s}: nol sebulan',f'Stasiun lain rata-rata {f(S.mean(oth(s)))} mm. Cek tipping bucket.'))
    ca=ch['ca']; cav=nn(ca or [])
    if ca and sum(x is None for x in ca): fa.append(flag('warn','CH rata-rata C.A. tidak lengkap',f'{sum(x is None for x in ca)} hari tanpa nilai R′ (ada stasiun catchment kosong).'))
    if cav:
        mx=max(cav); mi=ca.index(mx)
        smax=max(((x,s,i) for s in st for i,x in enumerate(ch['st'][s]) if x is not None),default=(0,'',0))
        tot={s:sum(nn(ch['st'][s])) for s in st}; ts=max(tot,key=tot.get)
        fa.append(flag('info','Hujan terbesar',f'R′ C.A. maks {f(mx)} mm ({mi+1} {BLN[m-1][:3]}). Stasiun: {smax[1]} {f(smax[0])} mm ({smax[2]+1} {BLN[m-1][:3]}). ΣR tertinggi {ts} {f(tot[ts])} mm. ΣR′ {f(sum(cav))} mm.'))
    # ---------- AWLR
    fl=[];rows=[]
    for s,v in lv.items():
        H=v.get('H') or [None]*n; E=v.get('E') or [None]*n; Q=v.get('Q')
        dd=[e-h/100 for h,e in zip(H,E) if h is not None and e is not None]
        dat=round(S.median(dd),3) if dd else DREF.get(s)
        sp=(max(dd)-min(dd)) if dd else 0
        mh=sum(x is None for x in H)
        qv=nn(Q) if Q else []
        flat=runlen(H)
        chip_='ok';ct='Baik'
        if mh==n: chip_,ct='na','Tanpa data'
        elif flat>=10: chip_,ct='bad','Sensor datar'; fl.append(flag('bad',f'{s}: H datar',f'{flat} hari berturut H = {f(max(H,key=H.count),1)} cm. Dugaan sensor tertimbun sedimen / di bawah nol.'))
        if Q is not None and qv and len(set(round(x,2) for x in qv))<=3 and (max(nn(H))-min(nn(H)))>10:
            chip_,ct='bad','Cek rating'; fl.append(flag('bad',f'{s}: Q hampir konstan',f'H {f(min(nn(H)),0)}–{f(max(nn(H)),0)} cm tapi Q {f(min(qv),2)}–{f(max(qv),2)} m³/s. Rating curve perlu dicek.'))
        if Q is not None and not qv and mh<n:
            if chip_=='ok': chip_,ct='warn','Tanpa Q'
            fl.append(flag('warn',f'{s}: belum ada debit','Kolom Q kosong; rating curve belum tersedia.'))
        if 0<mh<n:
            if chip_=='ok': chip_,ct='warn','Data kurang'
            fl.append(flag('warn',f'{s}: data kosong {mh} hari',f'{n-mh}/{n} hari ada data.'))
        ref=DREF.get(s)
        if dd and ref is not None and abs(dat-ref)>0.002:
            if chip_=='ok': chip_,ct='warn','Cek datum'
            fl.append(flag('warn',f'{s}: datum di file {f(dat,3)}',f'Histori stasiun mencatat datum {f(ref,3)} (selisih {f(dat-ref,3)} m). Kemungkinan datum lokasi lama; El di halaman ini mengikuti file.'))
        if sp>0.002: fl.append(flag('warn',f'{s}: El ≠ datum + H/100',f'Selisih sampai {f(sp*1000,0)} mm.'))
        rows.append({'n':s,'l':LOK.get(s,''),'d':dat,'H':rd(H,1),'Q':rd(Q,3) if Q is not None else None,'c':chip_,'ct':ct})
    if not any(x['t'].startswith('El ≠') or x['b'].endswith('El ≠ datum + H/100') for x in fl):
        fl.insert(0,flag('ok','El = datum + H/100 konsisten',f'Dicek di {len(rows)} stasiun, selisih &lt; 2 mm.'))
    if any(v.get('m2cm') for v in lv.values()): fl.append(flag('info','H Dam dalam meter di file','Dikonversi ke cm (×100) supaya sama dengan format 2025+.'))
    pam=next((r for r in rows if r['n']=='Pamona'),None)
    if pam:
        pe=[None if h is None else pam['d']+h/100 for h in pam['H']]; pv=nn(pe)
        if pv:
            bw=sum(x<510.1 for x in pv)
            fl.insert(1,flag('ok' if bw==0 else 'info',f'Pamona {f(min(pv),3)}–{f(max(pv),3)} mdpl',(f'Di bawah WLO 510,10 selama {bw}/{len(pv)} hari.' if bw else f'Di atas WLO 510,10 sepanjang bulan ({len(pv)} hari).')+(' H negatif = muka air di bawah nol papan (datum 509,567), wajar.' if min(nn(pam['H']))<0 else '')))
    # ---------- AWS
    fw=[]
    T=kl.get('T') or [None]*n
    mt=sum(x is None for x in T)
    if mt: fw.append(flag('warn',f'AWS kosong {mt} hari',f'Suhu, RH, angin, radiasi tidak tercatat {mt}/{n} hari.'))
    P=kl.get('P')
    if not P or not nn(P): fw.append(flag('info','Tekanan udara tidak ada','Format rekap bulan ini tanpa kolom tekanan / kolom kosong.'))
    elif sum(x is None for x in P)>mt: fw.append(flag('warn',f'Tekanan kosong {sum(x is None for x in P)} hari',''))
    Ev=kl.get('Ev')
    if not Ev or not nn(Ev): fw.append(flag('info','Penguapan belum diukur','Data panci penguapan mulai Januari 2026.'))
    else:
        me=[i+1 for i,x in enumerate(Ev) if x is None]
        if me: fw.append(flag('warn',f'Penguapan {n-len(me)}/{n} hari',f'Kosong tgl {", ".join(map(str,me))}. Untuk Neraca Air hari kosong diisi rata-rata bulanan.'))
        dup=[i+1 for i in range(1,n) if Ev[i] is not None and Ev[i]==Ev[i-1]]
        if dup: fw.append(flag('warn','Penguapan sama persis hari berurutan','Tgl '+', '.join(f'{d-1}–{d}' for d in dup)+'. Perlu dicek.'))
    sol=nn(kl.get('Sol') or [])
    if sol and max(sol)>800: fw.append(flag('bad','Radiasi janggal',f'Rata-rata harian maks {f(max(sol))} W/m², terlalu tinggi untuk rata-rata 24 jam. Cek sensor / rumus.'))
    rhx=nn(kl.get('RHx') or [])
    if rhx and sum(x>=99.9 for x in rhx)>=0.8*len(rhx): fw.append(flag('warn','RH maks jenuh 99,9',f'{sum(x>=99.9 for x in rhx)}/{len(rhx)} hari. Cek sensor RH (kalibrasi).'))
    if kl.get('fix'): fw.insert(0,flag('warn','Tanggal file salah',kl['fix']+'.'))
    out[key]={'n':n,'lbl':lbl,
      'ch':{'st':st,'v':[rd(ch['st'][s],1) for s in st],'ca':rd(ca,2)},
      'lv':rows,
      'kl':{k:rd(kl.get(k),2 if k in ('W','Ev') else 1) for k in ('T','Tx','Tn','RH','P','Sol','W','Ev')},
      'dir':kl.get('dir'),
      'fa':fa,'fl':fl,'fw':fw}
TELE=json.dumps(out,separators=(',',':'),ensure_ascii=False)
YEARS=sorted({k[:4] for k in out})

btn='min-height:36px;min-width:48px;padding:0 10px;border-radius:6px;border:1px solid {{b.bd}};background:{{b.bg}};color:{{b.fg}};font:inherit;font-size:13px;font-weight:500;cursor:pointer'
def sh(n,t,sub): return f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline"><h2 style="margin:0;font-size:18px;font-weight:600"><span style="color:#1F6FB2">{n}</span> {t}</h2><span style="font-size:12px;color:#5A6675">{sub}</span></div>'
def h3(t,r=''): return f'<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;align-items:baseline;margin-top:22px"><h3 style="margin:0;font-size:16px;font-weight:600">{t}</h3><span style="font-size:12px;color:#5A6675">{r}</span></div>'
def sec(id,c): return f'<section id="{id}" style="{CARD};scroll-margin-top:16px">\n{c}\n</section>'
def flags(lst): return f'<div style="display:flex;flex-direction:column;gap:12px"><template data-for="{lst}" data-as="g"><div style="display:flex;gap:10px;font-size:13px;line-height:1.45"><span style="flex:none;width:8px;height:8px;margin-top:6px;border-radius:50%;background:{{{{g.col}}}}"></span><div><b>{{{{g.b}}}}</b><br><span style="color:#5A6675">{{{{g.t}}}}</span></div></div></template></div>'
def flagsRow(lst): return f'<div style="display:flex;flex-wrap:wrap;gap:12px 24px;margin-top:16px;padding-top:14px;border-top:1px solid #E6EAEF"><template data-for="{lst}" data-as="g"><div style="display:flex;gap:10px;font-size:13px;line-height:1.45;flex:1 1 300px"><span style="flex:none;width:8px;height:8px;margin-top:6px;border-radius:50%;background:{{{{g.col}}}}"></span><div><b>{{{{g.b}}}}</b><br><span style="color:#5A6675">{{{{g.t}}}}</span></div></div></template></div>'
SVG='font-family:\'IBM Plex Mono\',monospace'
def axes(k):  # y grid + labels + x labels for chart k
    return (f'<g stroke="#E6EAEF"><template data-for="{k}.gy" data-as="t"><line x1="44" x2="684" y1="{{{{t.y}}}}" y2="{{{{t.y}}}}"></line></template></g>'
            f'<g font-size="12" fill="#5A6675" text-anchor="end"><template data-for="{k}.gy" data-as="t"><text x="38" y="{{{{t.ty}}}}">{{{{t.t}}}}</text></template></g>'
            f'<text x="44" y="10" font-size="11" fill="#5A6675">{{{{{k}.unit}}}}</text>'
            '<g font-size="12" fill="#5A6675" text-anchor="middle"><template data-for="xl" data-as="t"><text x="{{t.x}}" y="284">{{t.t}}</text></template></g>'
            '<text x="684" y="298" text-anchor="end" font-size="11" fill="#5A6675">{{lbl}}</text>')

def build(alat):
    status=('<div style="display:flex;align-items:center;gap:10px;background:{{st.bg}};border:1px solid {{st.bd}};color:{{st.fg}};padding:10px 14px;border-radius:8px;font-size:14px">'
            '<span style="width:10px;height:10px;border-radius:50%;background:{{st.dot}}"></span><b>{{st.t}}</b><span>{{st.msg}}</span></div>')
    filt=(f'<section style="{CARD};display:flex;flex-wrap:wrap;gap:14px 28px;align-items:center" aria-label="Filter periode">'
      '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px"><span style="font-size:13px;font-weight:600;min-width:44px">Tahun</span>'
      f'<template data-for="years" data-as="b"><button type="button" data-on-click="b.pick" aria-pressed="{{{{b.on}}}}" style="{btn}">{{{{b.t}}}}</button></template></div>'
      '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px"><span style="font-size:13px;font-weight:600;min-width:44px">Bulan</span>'
      f'<template data-for="months" data-as="b"><button type="button" data-on-click="b.pick" aria-pressed="{{{{b.on}}}}" disabled="{{{{b.dis}}}}" title="{{{{b.tt}}}}" style="{btn}">{{{{b.t}}}}</button></template></div>'
      '<span style="font-size:12px;color:#5A6675;margin-left:auto">Sumber: Drive "Laporan Bulanan Hidrologi PLTA Poso" · Jan 2023 – Nov 2026</span></section>')
    # 1 ARR
    hieto=(h2('Hietograf CH rata-rata C.A. Danau Poso (Thiessen)','<span style="font-size:12px;color:#5A6675">mm/hari</span>')+
      f'<svg role="img" aria-label="Grafik batang curah hujan rata-rata catchment Danau Poso harian {{{{lbl}}}}" viewBox="0 0 700 300" style="width:100%;height:auto;margin-top:12px;{SVG}">'
      +axes('ha')+'<template data-for="ha.bars" data-as="r"><rect x="{{r.x}}" y="{{r.y}}" width="{{r.w}}" height="{{r.h}}" fill="{{r.f}}"><title>{{r.t}}</title></rect></template>'
      '<template data-for="ha.miss" data-as="r"><text x="{{r.x}}" y="258" font-size="11" fill="#9A1C12" text-anchor="middle">–</text></template>'
      '<text x="{{ha.mx}}" y="{{ha.my}}" font-size="12" fill="#14202E" text-anchor="middle" font-weight="600">{{ha.mv}}</text></svg>')
    heat=(h3('Matriks CH harian per stasiun','angka di sel = hari ≥ 50 mm')+
      f'<svg role="img" aria-label="Matriks curah hujan harian per stasiun ARR {{{{lbl}}}}" viewBox="0 0 700 {{{{hm.h}}}}" style="width:100%;height:auto;margin-top:10px;{SVG}">'
      '<template data-for="hm.rows" data-as="r"><text x="96" y="{{r.y}}" font-size="12" fill="#14202E" text-anchor="end" font-family="IBM Plex Sans">{{r.n}}</text></template>'
      '<template data-for="hm.cells" data-as="c"><rect x="{{c.x}}" y="{{c.y}}" width="{{hm.cw}}" height="20" rx="2" fill="{{c.f}}" stroke="{{c.s}}"><title>{{c.t}}</title></rect></template>'
      '<template data-for="hm.big" data-as="c"><text x="{{c.x}}" y="{{c.y}}" font-size="9" fill="#fff" text-anchor="middle">{{c.v}}</text></template>'
      '<g font-size="11" fill="#5A6675" text-anchor="middle"><template data-for="hm.xl" data-as="t"><text x="{{t.x}}" y="{{hm.ly}}">{{t.t}}</text></template></g></svg>'
      +leg([('width:14px;height:10px;background:#EEF1F4;border:1px solid #DDE2E8','0'),('width:14px;height:10px;background:#D6E6F4','&lt; 5'),('width:14px;height:10px;background:#9CC3E6','5–20'),('width:14px;height:10px;background:#4F8FC9','20–50'),('width:14px;height:10px;background:#1A4F80','≥ 50 mm'),('width:14px;height:10px;background:#fff;border:1px dashed #B42318','kosong')]))
    arr=(sh('1','Data Stasiun ARR','{{arrSub}}')+
      f'<div style="display:flex;flex-wrap:wrap;gap:24px;margin-top:14px"><div style="flex:1 1 480px;min-width:0">{hieto}</div><div style="flex:1 1 480px;min-width:0">{heat}</div></div>'
      +flagsRow('fa'))
    # 2 AWLR
    awC=(h2('Elevasi muka air · AWLR Pamona (outlet danau) &amp; Dam',leg([('width:14px;height:3px;background:#1F6FB2','Pamona'),('width:14px;height:3px;background:#C2621A','Dam'),('width:14px;border-top:2px dashed #B42318','WLO 510,10')]))+
      f'<svg role="img" aria-label="Grafik elevasi harian AWLR Pamona dan AWLR Dam {{{{lbl}}}}" viewBox="0 0 700 300" style="width:100%;height:auto;margin-top:12px;{SVG}">'
      +axes('aw')+'<template data-if="aw.wlo"><line x1="44" x2="684" y1="{{aw.wy}}" y2="{{aw.wy}}" stroke="#B42318" stroke-dasharray="5 4" stroke-width="1.5"></line><text x="50" y="{{aw.wty}}" font-size="11" fill="#9A1C12">WLO 510,10</text></template>'
      '<path d="{{aw.pp}}" fill="none" stroke="#1F6FB2" stroke-width="2.5" stroke-linejoin="round"></path><path d="{{aw.pd}}" fill="none" stroke="#C2621A" stroke-width="2.5" stroke-linejoin="round"></path>'
      '<text x="680" y="{{aw.ly1}}" font-size="12" fill="#174F80" text-anchor="end">{{aw.l1}}</text><text x="680" y="{{aw.ly2}}" font-size="12" fill="#8A4210" text-anchor="end">{{aw.l2}}</text></svg>')
    awF='<h2 style="margin:0;font-size:16px;font-weight:600">Catatan kualitas data AWLR</h2>'+flags('fl')
    split_=lambda l,r,a=3,b=2:f'<div style="display:flex;flex-wrap:wrap;gap:24px;margin-top:14px"><div style="flex:{a} 1 480px;min-width:0">{l}</div><div style="flex:{b} 1 320px;min-width:0;display:flex;flex-direction:column;gap:12px">{r}</div></div>'
    cols=[('Stasiun',9,'l'),('Lokasi',13,'l'),('Datum',8,'r'),('H rata',8,'r'),('H min–maks',11,'r'),('El rata',9,'r'),('Q rata',8,'r'),('Q min–maks',12,'r'),('Tren H',12,'r'),('Kualitas',10,'l')]
    th='<thead><tr>'+''.join(f'<th scope="col" style="width:{w}%;{"text-align:left" if a=="l" else ""}">{t}</th>' for t,w,a in cols)+'</tr></thead>'
    tb=(f'<tbody style="{MONO}"><template data-for="rows" data-as="r"><tr><th scope="row" style="text-align:left;{SANS};font-weight:500">{{{{r.n}}}}</th><td style="text-align:left;{SANS}">{{{{r.l}}}}</td>'
        '<td>{{r.d}}</td><td>{{r.hm}}</td><td style="white-space:nowrap">{{r.hr}}</td><td>{{r.em}}</td><td>{{r.qm}}</td><td style="white-space:nowrap">{{r.qr}}</td>'
        '<td><svg aria-hidden="true" viewBox="0 0 120 28" width="120" height="28" style="vertical-align:middle"><path d="{{r.sp}}" fill="none" stroke="#1F6FB2" stroke-width="1.5"></path></svg></td>'
        '<td style="text-align:left"><span style="display:inline-block;padding:2px 8px;border-radius:10px;font-size:12px;font-weight:600;background:{{r.cb}};color:{{r.cf}};white-space:nowrap">{{r.ct}}</span></td></tr></template></tbody>')
    awT=(h3('Rekap stasiun AWLR · rata-rata harian {{lbl}}','H dalam cm · El dalam mdpl · Q dalam m³/s')+
      f'<div style="overflow-x:auto;margin-top:12px"><table class="t" style="min-width:1060px">{th}{tb}</table></div>'
      +note('El dihitung dari datum + H/100 (dicek sama dengan kolom El di file). Tren H = 1 garis per hari dalam bulan terpilih. H Pamona negatif = muka air di bawah nol papan (datum 509,567).'))
    awlr=sh('2','Data Stasiun AWLR','{{awSub}}')+split_(awC,awF)+awT
    # 3 AWS
    kpi=lambda lbl,v,u,sb:f'<div style="flex:1 1 150px;border:1px solid #E6EAEF;border-radius:8px;padding:12px 14px"><div style="font-size:12px;color:#5A6675">{lbl}</div><div style="font-size:24px;font-weight:600;{MONO};margin-top:2px">{v} <span style="font-size:13px;font-weight:400;color:#5A6675;{SANS}">{u}</span></div><div style="font-size:12px;color:#5A6675;margin-top:2px">{sb}</div></div>'
    kp=('<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:14px">'+kpi('Suhu rata-rata','{{k.t}}','°C','{{k.ts}}')+kpi('Kelembaban','{{k.rh}}','%','{{k.rhs}}')+kpi('Tekanan','{{k.p}}','hPa','{{k.ps}}')
        +kpi('Radiasi matahari','{{k.sol}}','W/m²','rata-rata 24 jam')+kpi('Angin','{{k.w}}','m/s','{{k.ws}}')+kpi('Penguapan panci','{{k.ev}}','mm/hari','{{k.evs}}')+'</div>')
    evC=(h2('Penguapan harian (panci timbang elektronik)',leg([('width:14px;height:10px;background:#2E7D4F','mm/hari'),('width:14px;height:10px;background:#F3F5F7;border:1px solid #DDE2E8','tidak ada data'),('width:14px;border-top:2px dashed #14202E','rata-rata {{k.ev}}')]))+
      f'<template data-if="ev.has"><svg role="img" aria-label="Grafik batang penguapan harian AWS Tentena {{{{lbl}}}}" viewBox="0 0 700 300" style="width:100%;height:auto;margin-top:12px;{SVG}">'
      +axes('ev')+'<template data-for="ev.gap" data-as="r"><rect x="{{r.x}}" y="16" width="{{r.w}}" height="248" fill="#F3F5F7"></rect><text x="{{r.cx}}" y="258" font-size="11" fill="#9A1C12" text-anchor="middle">–</text></template>'
      '<template data-for="ev.bars" data-as="r"><rect x="{{r.x}}" y="{{r.y}}" width="{{r.w}}" height="{{r.h}}" fill="#2E7D4F"><title>{{r.t}}</title></rect></template>'
      '<line x1="44" x2="684" y1="{{ev.ya}}" y2="{{ev.ya}}" stroke="#14202E" stroke-dasharray="5 4"></line></svg></template>'
      '<template data-if="ev.none"><div style="margin-top:12px;min-height:200px;display:flex;align-items:center;justify-content:center;text-align:center;border:1px dashed #C9D1DA;border-radius:8px;color:#5A6675;font-size:13px;padding:16px">Belum ada data penguapan untuk {{lbl}}.<br>Panci timbang elektronik tercatat mulai Januari 2026.</div></template>')
    tC=(h2('Suhu udara harian',leg([('width:14px;height:10px;background:#F6DCC7','min–maks'),('width:14px;height:3px;background:#C2621A','rata-rata')]))+
      f'<svg role="img" aria-label="Grafik suhu udara harian minimum, maksimum dan rata-rata AWS Tentena {{{{lbl}}}}" viewBox="0 0 700 300" style="width:100%;height:auto;margin-top:12px;{SVG}">'
      +axes('tc')+'<path d="{{tc.band}}" fill="#F6DCC7"></path><path d="{{tc.pt}}" fill="none" stroke="#C2621A" stroke-width="2.5" stroke-linejoin="round"></path></svg>')
    aws=sh('3','Data Stasiun AWS','AWS Tentena (Sta. 03) + panci penguapan · rata-rata harian {{lbl}}')+kp+split_(evC,tC,1,1)+flagsRow('fw')
    subnav='<nav aria-label="Bagian halaman" style="display:flex;flex-wrap:wrap;gap:8px">'+''.join(f'<a href="#{i}" style="display:inline-flex;align-items:center;min-height:40px;padding:0 14px;border:1px solid #C9D1DA;border-radius:20px;background:#fff;color:#14202E;text-decoration:none;font-size:13px;font-weight:500">{t}</a>' for i,t in [('arr','1 · ARR'),('awlr','2 · AWLR'),('aws','3 · AWS')])+'</nav>'
    return '\n'.join([head('Data Telemetri','Realisasi {{lbl}} · {{nArr}} ARR · {{nAw}} AWLR · 1 AWS + panci penguapan',status),filt,subnav,sec('arr',arr),sec('awlr',awlr),sec('aws',aws)])

SCRIPT=r'''const TELE = __TELE__;
class Component extends DCLogic {
  constructor(p) { super(p); this.state = { y: '2026', m: 11 }; }
  renderVals() {
    const KEYS = Object.keys(TELE).sort(), BL = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    let { y, m } = this.state;
    let key = y + '-' + String(m).padStart(2, '0');
    if (!TELE[key]) { const last = KEYS.filter((k) => k.startsWith(y)).pop() || KEYS[KEYS.length - 1]; key = last; y = key.slice(0, 4); m = +key.slice(5); }
    const T = TELE[key], n = T.n, XW = 640 / n;
    const f = (v, d) => v == null || !isFinite(v) ? '–' : v.toLocaleString('id-ID', { minimumFractionDigits: d, maximumFractionDigits: d });
    const nn = (a) => (a || []).filter((v) => v != null);
    const mean = (a) => { const v = nn(a); return v.length ? v.reduce((s, x) => s + x, 0) / v.length : null; };
    const cx = (i) => 44 + (i + 0.5) * XW, bw = Math.min(16, XW * 0.62);
    const step = (r) => { const p = Math.pow(10, Math.floor(Math.log10(r))), q = r / p; return (q <= 1 ? 1 : q <= 2 ? 2 : q <= 2.5 ? 2.5 : q <= 5 ? 5 : 10) * p; };
    const scale = (lo, hi, k, dec, unit) => {
      const s = step((hi - lo) / k || 1); lo = Math.floor(lo / s + 1e-9) * s; hi = Math.max(lo + s, Math.ceil(hi / s - 1e-9) * s);
      const Y = (v) => 264 - (v - lo) / (hi - lo) * 248, gy = [];
      for (let v = lo; v <= hi + s / 1e6; v += s) gy.push({ y: Y(v).toFixed(1), ty: (Y(v) + 4).toFixed(1), t: f(v, dec) });
      return { Y, gy, unit, lo, hi };
    };
    const path = (a, Y) => { let p = '', pen = false; a.forEach((v, i) => { if (v == null) { pen = false; return; } p += (pen ? 'L' : 'M') + cx(i).toFixed(1) + ' ' + Y(v).toFixed(1) + ' '; pen = true; }); return p.trim(); };
    const xl = [1, 5, 10, 15, 20, 25, n].map((d) => ({ x: cx(d - 1).toFixed(1), t: d }));
    const COL = { bad: '#B42318', warn: '#B7791F', info: '#1F6FB2', ok: '#2E7D4F' };
    const fl = (a) => a.map((g) => ({ b: g.b, t: g.t.replace(/&lt;/g, '<'), col: COL[g.k] }));
    const mon = BL[m - 1];
    // ARR
    const ca = T.ch.ca || [], cav = nn(ca), mx = cav.length ? Math.max(...cav) : 0, mi = ca.indexOf(mx);
    const ha = scale(0, Math.max(mx, 10), 4, 0, 'mm');
    ha.bars = ca.map((v, i) => v ? { x: (cx(i) - bw / 2).toFixed(1), y: ha.Y(v).toFixed(1), w: bw.toFixed(1), h: (264 - ha.Y(v)).toFixed(1), f: '#4F8FC9', t: (i + 1) + ' ' + mon + ': ' + f(v, 1) + ' mm' } : null).filter(Boolean);
    ha.miss = ca.map((v, i) => v == null ? { x: cx(i).toFixed(1) } : null).filter(Boolean);
    Object.assign(ha, { mx: mi >= 0 ? cx(mi).toFixed(1) : -99, my: (ha.Y(mx) - 6).toFixed(1), mv: mx > 0 ? f(mx, 1) : '' });
    const rc = (v) => v == null ? '#FFFFFF' : v === 0 ? '#EEF1F4' : v < 5 ? '#D6E6F4' : v < 20 ? '#9CC3E6' : v < 50 ? '#4F8FC9' : '#1A4F80';
    const cw = 586 / n, hm = { rows: [], cells: [], big: [], xl: [], cw: (cw - 2).toFixed(1) };
    T.ch.st.forEach((s, k) => {
      const yy = 8 + k * 24; hm.rows.push({ y: yy + 15, n: s });
      T.ch.v[k].forEach((v, i) => {
        const x = 104 + i * cw;
        hm.cells.push({ x: x.toFixed(1), y: yy, f: rc(v), s: v == null ? '#B42318' : 'none', t: s + ' ' + (i + 1) + ' ' + mon + ': ' + (v == null ? 'kosong' : f(v, 1) + ' mm') });
        if (v != null && v >= 50) hm.big.push({ x: (x + cw / 2 - 1).toFixed(1), y: yy + 14, v: Math.round(v) });
      });
    });
    hm.ly = 8 + T.ch.st.length * 24 + 12; hm.h = hm.ly + 8;
    hm.xl = [1, 5, 10, 15, 20, 25, n].map((d) => ({ x: (104 + (d - 1) * cw + cw / 2 - 1).toFixed(1), t: d }));
    // AWLR
    const row = (nm) => T.lv.find((r) => r.n === nm), el = (r) => r ? r.H.map((h) => h == null ? null : r.d + h / 100) : [];
    const pam = el(row('Pamona')), dam = el(row('Dam')), all = nn(pam.concat(dam));
    const lo0 = all.length ? Math.min(...all) : 509, hi0 = all.length ? Math.max(...all) : 510;
    const aw = scale(lo0 - 0.05, hi0 + 0.05, 5, 1, 'mdpl');
    aw.pp = path(pam, aw.Y); aw.pd = path(dam, aw.Y);
    aw.wlo = 510.1 >= aw.lo && 510.1 <= aw.hi; aw.wy = aw.Y(510.1).toFixed(1); aw.wty = (aw.Y(510.1) - 5).toFixed(1);
    const lastOf = (a) => { for (let i = a.length - 1; i >= 0; i--) if (a[i] != null) return a[i]; return null; };
    const lp = lastOf(pam), ld = lastOf(dam);
    aw.l1 = lp == null ? '' : f(lp, 3); aw.l2 = ld == null ? '' : f(ld, 3);
    let y1 = lp == null ? 0 : aw.Y(lp), y2 = ld == null ? 0 : aw.Y(ld);
    if (y1 <= y2) { y1 -= 8; y2 += 18; } else { y1 += 18; y2 -= 8; }
    aw.ly1 = Math.max(26, Math.min(260, y1)).toFixed(1); aw.ly2 = Math.max(26, Math.min(260, y2)).toFixed(1);
    const CH = { ok: ['#E7F3EC', '#1E5C38'], bad: ['#FBE9E7', '#9A1C12'], warn: ['#FBF3E4', '#6B4410'], na: ['#EEF1F4', '#3D4A59'] };
    const rows = T.lv.map((r) => {
      const H = nn(r.H), Q = nn(r.Q), E = nn(el(r));
      let sp = '';
      if (H.length) { const a = Math.min(...H), b = Math.max(...H), g = (b - a) || 1, pen = [false];
        r.H.forEach((x, i) => { if (x == null) { pen[0] = false; return; } sp += (pen[0] ? 'L' : 'M') + (2 + i * 116 / (n - 1)).toFixed(1) + ' ' + (26 - (x - a) / g * 22).toFixed(1) + ' '; pen[0] = true; }); }
      return { n: r.n, l: r.l, d: f(r.d, 3), hm: f(mean(H), 1), hr: H.length ? f(Math.min(...H), 0) + ' – ' + f(Math.max(...H), 0) : '–', em: f(mean(E), 3),
        qm: Q.length ? f(mean(Q), 2) : '–', qr: Q.length ? f(Math.min(...Q), 2) + ' – ' + f(Math.max(...Q), 2) : '–', sp: sp.trim() || 'M0 0', ct: r.ct, cb: CH[r.c][0], cf: CH[r.c][1] };
    });
    // AWS
    const K = T.kl, ev = K.Ev || [], evn = nn(ev), evm = mean(ev);
    const dirs = {}; (T.dir || []).forEach((d) => { if (d) dirs[d] = (dirs[d] || 0) + 1; });
    const dTop = Object.entries(dirs).sort((a, b) => b[1] - a[1])[0];
    const k = {
      t: f(mean(K.T), 1), ts: nn(K.Tn).length ? 'min ' + f(Math.min(...nn(K.Tn)), 1) + ' · maks ' + f(Math.max(...nn(K.Tx)), 1) : 'tidak ada data',
      rh: f(mean(K.RH), 1), rhs: nn(K.RH).length ? f(Math.min(...nn(K.RH)), 1) + ' – ' + f(Math.max(...nn(K.RH)), 1) + ' (rata harian)' : 'tidak ada data',
      p: f(mean(K.P), 1), ps: nn(K.P).length ? f(Math.min(...nn(K.P)), 1) + ' – ' + f(Math.max(...nn(K.P)), 1) : 'tidak tercatat',
      sol: f(mean(K.Sol), 1), w: f(mean(K.W), 2), ws: dTop ? 'dominan ' + dTop[0] + ' (' + dTop[1] + '/' + n + ' hari)' : 'arah tidak tercatat',
      ev: f(evm, 2), evs: evn.length ? evn.length + '/' + n + ' hari ada data' : 'belum diukur'
    };
    const evS = scale(0, Math.max(6, evn.length ? Math.max(...evn) : 6), 6, 0, 'mm');
    const evo = { has: evn.length > 0, none: evn.length === 0, gy: evS.gy, unit: 'mm', ya: evm == null ? -10 : evS.Y(evm).toFixed(1),
      bars: ev.map((v, i) => v != null ? { x: (cx(i) - bw / 2).toFixed(1), y: evS.Y(v).toFixed(1), w: bw.toFixed(1), h: (264 - evS.Y(v)).toFixed(1), t: (i + 1) + ' ' + mon + ': ' + f(v, 2) + ' mm' } : null).filter(Boolean),
      gap: evn.length ? Array.from({ length: n }, (_, i) => ev[i] == null ? { x: (cx(i) - bw / 2).toFixed(1), w: bw.toFixed(1), cx: cx(i).toFixed(1) } : null).filter(Boolean) : [] };
    const tn = nn(K.Tn), tx = nn(K.Tx);
    const tc = scale(tn.length ? Math.min(...tn) - 1 : 18, tx.length ? Math.max(...tx) + 1 : 40, 5, 0, '°C');
    let band = '', seg = [];
    const flush = () => { if (seg.length) { band += 'M' + seg.map((i) => cx(i).toFixed(1) + ' ' + tc.Y(K.Tx[i]).toFixed(1)).join(' L') + ' L' + seg.slice().reverse().map((i) => cx(i).toFixed(1) + ' ' + tc.Y(K.Tn[i]).toFixed(1)).join(' L') + ' Z '; seg = []; } };
    for (let i = 0; i < n; i++) { if (K.Tx && K.Tn && K.Tx[i] != null && K.Tn[i] != null) seg.push(i); else flush(); }
    flush();
    tc.band = band.trim() || 'M0 0'; tc.pt = path(K.T || [], tc.Y) || 'M0 0';
    // status + filter
    const iss = [].concat(T.fa, T.fl, T.fw).filter((g) => g.k === 'bad' || g.k === 'warn');
    const bad = iss.some((g) => g.k === 'bad');
    const st = iss.length ? { bg: bad ? '#FBE9E7' : '#FBF3E4', bd: bad ? '#F0B8B1' : '#E8CFA0', fg: bad ? '#9A1C12' : '#6B4410', dot: bad ? '#B42318' : '#B7791F', t: iss.length + ' catatan kualitas data', msg: iss.slice(0, 3).map((g) => g.b.replace(/:.*/, '')).join(' · ') + (iss.length > 3 ? ' …' : '') }
      : { bg: '#E7F3EC', bd: '#B9DCC6', fg: '#1E5C38', dot: '#2E7D4F', t: 'Data lengkap', msg: 'tidak ada catatan kualitas data' };
    const on = { bg: '#1F6FB2', fg: '#fff', bd: '#1F6FB2' }, off = { bg: '#fff', fg: '#14202E', bd: '#C9D1DA' }, dis = { bg: '#F3F5F7', fg: '#9AA5B1', bd: '#E6EAEF' };
    const years = [...new Set(KEYS.map((x) => x.slice(0, 4)))].map((t) => Object.assign({ t, on: String(t === y), pick: () => this.setState({ y: t }) }, t === y ? on : off));
    const months = BL.map((t, i) => { const has = !!TELE[y + '-' + String(i + 1).padStart(2, '0')], sel = i + 1 === m;
      return Object.assign({ t, on: String(sel), dis: !has, tt: has ? BLN(i) + ' ' + y : 'Belum ada data ' + BLN(i) + ' ' + y, pick: () => { if (has) this.setState({ m: i + 1 }); } }, !has ? dis : sel ? on : off); });
    function BLN(i) { return ['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'][i]; }
    const nArr = T.ch.st.length, nAw = T.lv.length;
    return { lbl: T.lbl, nArr, nAw, st, years, months, xl, ha, hm, aw, rows, k, ev: evo, tc,
      fa: fl(T.fa), fl: fl(T.fl), fw: fl(T.fw),
      arrSub: nArr + ' stasiun · tipping bucket · CH harian ' + T.lbl, awSub: nAw + ' stasiun · muka air' + (T.lv.some((r) => nn(r.Q).length) ? ' & debit' : '') };
  }
}'''.replace('__TELE__',TELE)
