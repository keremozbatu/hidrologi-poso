import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
import sys,json;sys.path.insert(0,SRC)
from common import *
from pyproj import Transformer
D=json.load(open(SRC_D+'/data.json'))
SANS="font-family:'IBM Plex Sans',sans-serif"
X0,X1,Y0,Y1=198810.046875,266960.046875,9743315.5,9817555.5
tr=Transformer.from_crs(4326,32751,always_xy=True)
def f(v,d=1):
    if v is None: return '–'
    return f'{v:,.{d}f}'.replace(',','X').replace('.',',').replace('X','.')
def chipS(t,kind):
    c={'ok':('#E7F3EC','#1E5C38'),'bad':('#FBE9E7','#9A1C12'),'warn':('#FBF3E4','#6B4410'),'info':('#E3EEF8','#174F80'),'na':('#EEF1F4','#3D4A59')}[kind]
    return f'<span style="display:inline-block;padding:2px 8px;border-radius:10px;font-size:12px;font-weight:600;background:{c[0]};color:{c[1]};white-space:nowrap">{t}</span>'
COL={'ARR':'#14202E','AWLR':'#C2621A','AWS':'#1F6FB2','Penguapan':'#2E7D4F','NA':'#8A95A3'}
def mk(t,small=False):
    c=COL[t]
    if t=='ARR': return f'<span style="display:block;width:0;height:0;border-left:7px solid transparent;border-right:7px solid transparent;border-bottom:12px solid {c}"></span>'
    if t=='AWLR': return f'<span style="display:block;width:12px;height:12px;border-radius:50%;background:{c};border:2px solid #fff;box-shadow:0 0 0 1px {c}"></span>'
    if t=='AWS': return f'<span style="display:block;width:11px;height:11px;background:{c};border:2px solid #fff;box-shadow:0 0 0 1px {c}"></span>'
    if t=='Penguapan': return f'<span style="display:block;width:10px;height:10px;transform:rotate(45deg);background:{c};border:2px solid #fff;box-shadow:0 0 0 1px {c}"></span>'
    return f'<span style="display:block;width:0;height:0;border-left:7px solid transparent;border-right:7px solid transparent;border-bottom:12px solid {c};opacity:.8"></span>'
st={s['nama']:s for s in D['st']}

KDOT={'ok':'#2E7D4F','warn':'#B7791F','bad':'#B42318','na':'#8A95A3'}
KAL=[  # per pin, urutan sama dengan PINS
 ('Bendungan Poso 1','warn',[('ARR Sulewana · tipping bucket HS TB3-0.2 · SN 92-448','19 Okt 2026','ok','Baik','6,4 mm: koreksi −0,03 mm (+0,5 %) · lapangan BBMKG IV · Sert.FC-RR/049 A'),
   ('AWLR Dam · Waterpilot FMX21 (E+H)','Okt 2021','bad','Lewat > 5 th','inspeksi dari sertifikat sensor; belum ada kalibrasi baru')]),
 ('Tentena','warn',[('AWS · tipping bucket HS TB3-0.2 · SN 92-216','19 Okt 2026','ok','Baik','6,4 mm: koreksi −0,02 mm (+0,3 %) · lapangan BBMKG IV · Sert.FC-RR/049 B'),
   ('AWS · termohigrometer BME280','27 Mei 2024','warn','T baik · RH koreksi','T −0,30…+0,03 °C · RH baca 0,5–5,6 %RH lebih rendah'),
   ('AWS · anemometer WSS20 + arah WDS20','22 Mei 2024','ok','Baik','kecepatan +0,19…−0,71 m/s · arah ≤ 0,2°'),
   ('AWS · pyranometer ZTS-300Al-RA-I20','30 Mei 2024','warn','Lolos · baca tinggi','11,7 % di atas standar (komparasi, SKet)'),
   ('Panci penguapan · 2 timbangan HAIWELL','5 Jul 2024','ok','Baik','U ±0,88 g · batas unjuk kerja 3,08 / 3,58 g'),
   ('AWS? · tipping bucket RS-YL-NO1-5-02','6 Jun 2024','warn','Perlu koreksi','baca 14–20 % lebih rendah · lokasi tidak tercantum, order sama dengan sensor AWS'),
   ('ARR Tentena · AWLR Pamona (TL231)','–','na','Belum ada data','tidak ada sertifikat dengan lokasi ini')]),
 ('Salukaia','na',[('ARR Salukaia · tipping bucket','–','na','Belum dipetakan','8 sertifikat lab 2023–2025 hanya mencantumkan SN; lokasi belum diketahui')]),
 ('Meko','na',[('AWLR Meko · TL231','–','na','Belum ada data','belum ada sertifikat; H datar berbulan-bulan, cek nol vs papan duga')]),
 ('Panjo','na',[('ARR Panjo · tipping bucket','–','na','Belum dipetakan','sertifikat lab hanya ber-SN')]),
 ('Tindoli','na',[('ARR Tindoli · tipping bucket','–','na','Belum dipetakan','sertifikat lab hanya ber-SN')]),
 ('Mayasari','na',[('ARR Mayasari · tipping bucket','–','na','Belum dipetakan','sertifikat lab hanya ber-SN')]),
 ('Kodina','na',[('AWLR Kodina · TL231','–','na','Belum ada data','belum ada sertifikat')]),
 ('Peura',None,[('ARR Peura','–','na','Non-aktif','non-aktif sejak 2018')]),
 ('Taipa',None,[('ARR Taipa','–','na','Non-aktif','non-aktif sejak 2018')])]
_PK=[0]
def pin(names,types,label,sub='',side='r',dy=0):
    s=st[names[0]]; x,y=s['px'],s['py']
    marks=''.join(f'<span style="display:flex;align-items:center;justify-content:center;width:16px;height:16px">{mk(t)}</span>' for t in types)
    c='#8A95A3' if types==['NA'] else '#14202E'
    lab=f'<span style="display:block;background:rgba(255,255,255,.92);border:1px solid {c};color:{c};border-radius:4px;padding:2px 6px;font-size:11px;font-weight:600;line-height:14px;white-space:nowrap">{label}'+(f'<span style="display:block;font-weight:400;color:#5A6675">{sub}</span>' if sub else '')+'</span>'
    if SITE:
        k=f'p{_PK[0]}'; kd=KAL[_PK[0]][1]; _PK[0]+=1
        dot=f'<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:{KDOT[kd]};margin-right:5px;vertical-align:1px"></span>' if kd else ''
        lab=f'<button type="button" onClick="{{{{pk.{k}}}}}" aria-label="Kalibrasi alat di {label}" style="all:unset;cursor:pointer;display:block;border-radius:4px;box-shadow:{{{{pb.{k}}}}}"><span style="display:block;background:rgba(255,255,255,.95);border:1px solid {c};color:{c};border-radius:4px;padding:2px 6px;font-size:11px;font-weight:600;line-height:14px;white-space:nowrap">{dot}{label}'+(f'<span style="display:block;font-weight:400;color:#5A6675">{sub}</span>' if sub else '')+'</span></button>'
    pos=(f'left:{10+8*(len(types)-1)}px' if side=='r' else f'right:{10+8*(len(types)-1)}px')
    ttl=' · '.join(f"{n} ({st[n]['lat']:.5f}, {st[n]['lon']:.5f})" for n in names)
    return f'<div title="{ttl}" style="position:absolute;left:{x}%;top:{y}%;width:0;height:0">\n<div style="position:absolute;left:0;top:0;transform:translate(-50%,-50%);display:flex;gap:0">{marks}</div>\n<div style="position:absolute;{pos};top:{dy}px;transform:translateY(-50%)">{lab}</div>\n</div>'
PINS=[
 pin(['AWLR Dam','ARR Sulewana'],['AWLR','ARR'],'Bendungan Poso 1','AWLR Dam · ARR Sulewana','l',14),
 pin(['ARR Tentena','AWS Tentena','AWS Tentena Penguapan','AWLR Pamona'],['ARR','AWS','Penguapan','AWLR'],'Tentena','ARR · AWS · Penguapan · AWLR Pamona','r'),
 pin(['ARR Salukaia'],['ARR'],'Salukaia','','r',-6),
 pin(['AWLR Meko'],['AWLR'],'Meko','','l',6),
 pin(['ARR Panjo'],['ARR'],'Panjo','','r'),
 pin(['ARR Tindoli'],['ARR'],'Tindoli','','r'),
 pin(['ARR Mayasari'],['ARR'],'Mayasari','','l'),
 pin(['AWLR Kodina'],['AWLR'],'Kodina','','r'),
 pin(['ARR Peura'],['NA'],'Peura','non-aktif 2018','r'),
 pin(['ARR Taipa'],['NA'],'Taipa','non-aktif 2018','l'),
]
# UTM grid overlay (viewBox in 10 m units -> 0..6815 x 0..7424)
W=X1-X0;H=Y1-Y0
g='<g stroke="#14202E" stroke-opacity=".18" stroke-width="6">'
gt='<g font-size="36" fill="#5A6675" font-family="IBM Plex Mono">'
for e in range(200000,267000,10000):
    x=(e-X0)/W*2350; g+=f'<line x1="{x:.0f}" x2="{x:.0f}" y1="0" y2="2560"></line>'; gt+=f'<text x="{x+10:.0f}" y="2545">{e//1000}</text>'
for n in range(9750000,9817000,10000):
    y=(Y1-n)/H*2560; g+=f'<line x1="0" x2="2350" y1="{y:.0f}" y2="{y:.0f}"></line>'; gt+=f'<text x="10" y="{y-10:.0f}">{n//1000}</text>'
grid=f'<svg aria-hidden="true" viewBox="0 0 2350 2560" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none">{g}</g>{gt}</g>'+\
 '<g transform="translate(2280 2420)"><path d="M0 -50 L22 22 L0 8 L-22 22 Z" fill="#14202E"></path><text y="62" font-size="38" text-anchor="middle" fill="#14202E" font-family="IBM Plex Sans" font-weight="600">U</text></g>'+\
 f'<g transform="translate(110 2470)"><rect width="{10000/W*2350:.0f}" height="12" fill="#14202E"></rect><text y="-10" font-size="36" fill="#14202E" font-family="IBM Plex Sans">10 km</text></g></svg>'
G=json.load(open(SRC_D+'/geo.json'))
CC=['#FFF5CC','#F3EAAE','#D6ECB8','#ADDCB9','#7FC8C2','#55AECF','#3A8CC4','#2A68A6','#1D4680']
RNG=['0–20','20–50','50–100','100–150','150–200','200–300','300–400','400–500','&gt; 500']
rivers=''.join(f'<path d="{G["riv"][str(o)]}" fill="none" stroke="#2F7FC1" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"></path>' for o,w in [('1',3),('2',5),('3',8),('4',11)])
zones=''.join(f'<path d="{z["p"]}"></path>' for z in G['zones'] if z['n']!='Danau Poso')
clsP=''.join(f'<path d="{{{{ch.k{k}}}}}" fill="{CC[k-1]}"></path>' for k in range(1,10))
geo=f'''<svg role="img" aria-label="Peta DAS Poso: batas DAS, zona sub-DAS, Danau Poso, sungai dan curah hujan bulanan" viewBox="0 0 2350 2560" style="position:absolute;inset:0;width:100%;height:100%">
<path d="{G['das']}" fill="#EEF2EC"></path>
<g opacity=".92">{clsP}</g>
<g fill="none" stroke="#FFFFFF" stroke-width="5" stroke-opacity=".9">{zones}</g>
<path d="{{{{iso}}}}" fill="none" stroke="#14202E" stroke-width="4" stroke-dasharray="14 10" stroke-opacity=".55"></path>
<g>{rivers}</g>
<path d="{G['lake']}" fill="#BFDDF2" stroke="#2F6FA0" stroke-width="5"></path>
<path d="{G['das']}" fill="none" stroke="#14202E" stroke-width="9" stroke-linejoin="round"></path>
</svg>'''
zl=''.join(f'<div style="position:absolute;left:{z["lx"]}%;top:{z["ly"]}%;transform:translate(-50%,-50%);text-align:center;font-size:10px;line-height:1.15;color:#14202E;font-weight:600;text-shadow:0 0 3px #fff,0 0 3px #fff,0 0 3px #fff;pointer-events:none;white-space:nowrap">{z["n"]}<br><span style="font-weight:500;{MONO}">{{{{zl.z{i}}}}}</span></div>' for i,z in enumerate(G['zones']) if z['n']!='Danau Poso')
arrow='<div style="position:absolute;left:75.4%;top:0;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;gap:2px;padding-top:4px"><svg aria-hidden="true" width="14" height="12" viewBox="0 0 14 12"><path d="M7 0 L14 12 L0 12 Z" fill="#C2621A"></path></svg><span style="background:rgba(255,255,255,.92);border:1px solid #C2621A;color:#8A4210;border-radius:4px;padding:2px 6px;font-size:11px;font-weight:600;white-space:nowrap">4 stasiun hilir, 15–29 km di utara batas peta</span></div>'
mapbox=f'''<div style="position:relative;width:100%;aspect-ratio:235 / 256;margin-top:12px;border-radius:8px;overflow:hidden;background:#F7F8FA;border:1px solid #C9D1DA">
{geo}
{grid}
{arrow}
{chr(10).join(PINS)}
</div>'''
mbtn='min-height:34px;min-width:44px;padding:0 8px;border-radius:6px;border:1px solid {{b.bd}};background:{{b.bg}};color:{{b.fg}};font:inherit;font-size:12px;font-weight:500;cursor:pointer'
months=f'''<div role="group" aria-label="Pilih bulan curah hujan" style="display:flex;flex-wrap:wrap;gap:4px;margin-top:10px">
<sc-for list="{{{{months}}}}" as="b" hint-placeholder-count="13">
<button type="button" onClick="{{{{b.pick}}}}" style="{mbtn}">{{{{b.t}}}}</button>
</sc-for>
</div>'''
left=h2('Peta DAS Poso · CH bulanan IDW &amp; lokasi stasiun','<span style="font-size:12px;color:#5A6675">UTM 51S (EPSG:32751) · grid 10 km</span>')+months+mapbox+'<p style="margin:10px 0 0;font-size:12px;color:#5A6675;line-height:1.5">Layer dari 2026-12-07 Peta Curah Hujan Bulanan IDW DAS Poso 2026.gpkg (batas DAS, 11 zona sub-DAS + danau, sungai orde 1–4, kelas CH &amp; isohyet IDW). Pin dari koordinat Data Histori Stasiun Telemetri. Arahkan kursor ke pin untuk lintang/bujur.</p>'
def lg(t,lbl,n): return f'<div style="display:flex;align-items:center;gap:8px;font-size:13px"><span style="display:flex;width:18px;justify-content:center">{mk(t)}</span><span><b>{lbl}</b> · {n}</span></div>'
outs=[('AWLR Tomasa','AWLR'),('ARR Pandiri','ARR'),('AWLR Watuawu','AWLR'),('AWLR Sayo','AWLR')]
outRows=''.join(f'<tr><th scope="row" style="text-align:left;font-weight:500;{SANS}">{n}</th><td style="text-align:left;{SANS}">{t}</td><td>{f(st[n]["lat"],4)}</td><td>{f(st[n]["lon"],4)}</td><td>{f((tr.transform(st[n]["lon"],st[n]["lat"])[1]-Y1)/1000,1)}</td></tr>' for n,t in outs)
clsLeg='<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4px 10px;font-size:12px;margin-top:6px">'+''.join(f'<span style="display:flex;align-items:center;gap:6px"><span style="width:16px;height:12px;flex:none;background:{c};border:1px solid #C9D1DA"></span>{r}</span>' for c,r in zip(CC,RNG))+'</div>'
zrows=f'''<sc-for list="{{{{zrows}}}}" as="z" hint-placeholder-count="13"><tr><th scope="row" style="text-align:left;font-weight:500;padding:5px 6px;{SANS}">{{{{z.n}}}}</th><td style="padding:5px 6px">{{{{z.l}}}}</td><td style="padding:5px 6px">{{{{z.c}}}}</td></tr></sc-for>'''
arows=f'''<sc-for list="{{{{arows}}}}" as="a" hint-placeholder-count="7"><tr><th scope="row" style="text-align:left;font-weight:500;padding:5px 6px;{SANS}">{{{{a.n}}}}</th><td style="padding:5px 6px">{{{{a.c}}}}</td><td style="padding:5px 6px">{{{{a.h}}}}</td><td style="text-align:left;padding:5px 6px;{SANS};color:{{{{a.uc}}}}">{{{{a.u}}}}</td></tr></sc-for>'''
right=h2('{{m.nama}}','<span style="font-size:12px;color:#5A6675">CH rata-rata DAS</span>')+f'''
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px">
<div style="border:1px solid #E6EAEF;border-radius:8px;padding:8px 10px"><div style="font-size:12px;color:#5A6675">IDW (mm)</div><div style="{MONO};font-size:20px">{{{{m.idw}}}}</div></div>
<div style="border:1px solid #E6EAEF;border-radius:8px;padding:8px 10px"><div style="font-size:12px;color:#5A6675">Thiessen (mm)</div><div style="{MONO};font-size:20px">{{{{m.th}}}}</div></div>
<div style="border:1px solid #E6EAEF;border-radius:8px;padding:8px 10px"><div style="font-size:12px;color:#5A6675">Selisih (%)</div><div style="{MONO};font-size:20px">{{{{m.d}}}}</div></div>
</div>
<p style="margin:0;font-size:12px;color:#5A6675;line-height:1.5">Rentang IDW {{{{m.rng}}}} mm · {{{{m.n}}}} stasiun dipakai. {{{{m.ket}}}}</p>
<div style="display:flex;flex-wrap:wrap;gap:16px">
<div style="flex:1 1 190px;min-width:0"><h3 style="margin:0;font-size:13px;font-weight:600">CH per zona (IDW)</h3>
<table class="t" style="font-size:12px;margin-top:6px"><thead><tr><th scope="col" style="width:44%;text-align:left;padding:5px 6px">Zona</th><th scope="col" style="width:28%;padding:5px 6px">km²</th><th scope="col" style="width:28%;padding:5px 6px">mm</th></tr></thead><tbody style="{MONO}">{zrows}</tbody></table></div>
<div style="flex:1 1 190px;min-width:0"><h3 style="margin:0;font-size:13px;font-weight:600">CH stasiun ARR</h3>
<table class="t" style="font-size:12px;margin-top:6px"><thead><tr><th scope="col" style="width:36%;text-align:left;padding:5px 6px">Stasiun</th><th scope="col" style="width:22%;padding:5px 6px">mm</th><th scope="col" style="width:20%;padding:5px 6px">hari</th><th scope="col" style="width:22%;text-align:left;padding:5px 6px">IDW</th></tr></thead><tbody style="{MONO}">{arows}</tbody></table></div>
</div>
<div style="border-top:1px solid #E6EAEF;padding-top:10px">
<h3 style="margin:0;font-size:13px;font-weight:600">Legenda</h3>
{clsLeg}
<div style="display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12px;margin-top:8px;color:#14202E">
<span><span style="display:inline-block;vertical-align:middle;width:18px;border-top:3px solid #14202E"></span> Batas DAS (1.918,9 km²)</span>
<span><span style="display:inline-block;vertical-align:middle;width:18px;border-top:2px dashed #5A6675"></span> Isohyet</span>
<span><span style="display:inline-block;vertical-align:middle;width:18px;border-top:2px solid #2F7FC1"></span> Sungai</span>
<span><span style="display:inline-block;vertical-align:middle;width:16px;height:10px;background:#BFDDF2;border:1px solid #2F6FA0"></span> Danau Poso</span>
</div>
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px;margin-top:8px">
{lg('ARR','ARR','7 aktif')}{lg('AWLR','AWLR','7')}{lg('AWS','AWS','1')}{lg('Penguapan','Penguapan','1')}{lg('NA','Non-aktif','2')}
</div>
</div>
<div style="border-top:1px solid #E6EAEF;padding-top:10px">
<h3 style="margin:0;font-size:13px;font-weight:600">Di luar extent peta (hilir)</h3>
<div style="overflow-x:auto;margin-top:6px"><table class="t" style="font-size:12px"><thead><tr><th scope="col" style="width:34%;text-align:left">Stasiun</th><th scope="col" style="width:16%;text-align:left">Jenis</th><th scope="col" style="width:17%">Lintang</th><th scope="col" style="width:17%">Bujur</th><th scope="col" style="width:16%">km utara</th></tr></thead><tbody style="{MONO}">{outRows}</tbody></table></div>
</div>'''
# station table
rows=[]
for s in D['st']:
    x,y=tr.transform(s['lon'],s['lat'])
    stt=chipS('Aktif','ok') if s['status']=='Aktif' else chipS('Non-aktif','na')
    pind=str(s['pindah']) if s['pindah'] else '–'
    area=s['area']+(f" · {s['subdas']}" if s['subdas'] else '')
    rows.append(f'<tr><th scope="row" style="text-align:left;font-weight:500;{SANS}">{s["nama"]}</th><td style="text-align:left;{SANS}">{s["sta"] or "–"}</td><td style="text-align:left;{SANS}">{s["jenis"]}</td><td style="text-align:left;{SANS}">{s["sensor"] or "–"}</td><td style="text-align:left;{SANS}">{area}</td><td>{f(s["lat"],5)}</td><td>{f(s["lon"],5)}</td><td>{f(x,0)}</td><td>{f(y,0)}</td><td>{f(s["datum"],3) if s["datum"] is not None else "–"}</td><td>{s["mulai"]}{"–"+str(s["akhir"]) if s["akhir"] else ""}</td><td>{pind}</td><td style="text-align:left;{SANS}">{stt}</td></tr>')
TH=lambda t,w,a='r':f'<th scope="col" style="width:{w}%;{"text-align:left" if a=="l" else ""}">{t}</th>'
bot=h2('Daftar 18 stasiun telemetri','<span style="font-size:12px;color:#5A6675">WGS84 &amp; UTM 51S · datum AWLR dalam mdpl</span>')+f'''
<div style="overflow-x:auto;margin-top:12px"><table class="t" style="min-width:1060px">
<thead><tr>{TH('Stasiun',12,'l')}{TH('No.',6,'l')}{TH('Jenis',7,'l')}{TH('Sensor',15,'l')}{TH('Area · sub-DAS',15,'l')}{TH('Lintang',7)}{TH('Bujur',7)}{TH('X UTM',6)}{TH('Y UTM',7)}{TH('Datum',5)}{TH('Operasi',6)}{TH('Pindah',4)}{TH('Status',7,'l')}</tr></thead>
<tbody style="{MONO}">
{chr(10).join(rows)}
</tbody></table></div>
<p style="margin:10px 0 0;font-size:12px;color:#5A6675;line-height:1.55">Catatan sumber: No. stasiun Sta. 14 dipakai 2× (Watuawu &amp; Penguapan), Sta. 01 &amp; 15 tidak ada. ARR Mayasari: koordinat terbaru beda ± 130 m dari header laporan Nov 2026. AWLR Watuawu: tanggal aktif di dokumen sebelum tanggal terpasang.</p>'''
body=head('Peta DAS','DAS Poso 1.918,9 km² · curah hujan bulanan IDW 2026 · overlay 18 stasiun telemetri')+'\n'+top(left,right)+'\n'+bottom(bot)
JS=json.dumps({'cls':G['cls'],'iso':G['iso'],'zch':G['zch'],'bulan':G['bulan'],'arr':G['arr'],'zones':[[z['n'],z['luas']] for z in G['zones']]},separators=(',',':'))
script='''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { m: 11 }; }
  renderVals() {
    const G = '''+JS+''';
    const { m } = this.state;
    const f = (v, d) => v.toFixed(d).replace('.', ',');
    const BL = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const ch = {}, zl = {};
    for (let k = 1; k <= 9; k++) ch['k' + k] = (m && G.cls[m] && G.cls[m][k]) || 'M0 0';
    G.zones.forEach((z, i) => { zl['z' + i] = m ? f(G.zch[m][i], 0) : ''; });
    const b = m ? G.bulan[m - 1] : null;
    const months = [{ t: 'Dasar', v: 0 }].concat(BL.map((t, i) => ({ t, v: i + 1 }))).map((o) => ({ t: o.t, pick: () => this.setState({ m: o.v }), bg: m === o.v ? '#1F6FB2' : '#fff', fg: m === o.v ? '#fff' : '#14202E', bd: m === o.v ? '#1F6FB2' : '#C9D1DA' }));
    const ST = ['Tentena','Salukaia','Panjo','Mayasari','Tindoli','Sulewana','Pandiri'];
    return {
      months, ch, zl, iso: (m && G.iso[m]) || 'M0 0',
      m: b ? { nama: 'CH ' + b.nama, idw: f(b.idw, 1), th: f(b.th, 1), d: (b.idw >= b.th ? '+' : '−') + f(Math.abs(b.idw - b.th) / b.th * 100, 1), rng: f(b.mn, 0) + '–' + f(b.mx, 0), n: b.n, ket: b.ket || '' }
             : { nama: 'Peta dasar', idw: '–', th: '–', d: '–', rng: '–', n: '–', ket: 'Pilih bulan untuk menampilkan kelas CH IDW.' },
      zrows: G.zones.map((z, i) => ({ n: z[0], l: f(z[1], 1), c: m ? f(G.zch[m][i], 1) : '–' })),
      arows: ST.map((s) => { const a = m && G.arr[m] && G.arr[m][s]; return { n: s, c: a ? f(a[0], 1) : '–', h: a ? a[1] + '/' + a[2] : '–', u: a ? (a[3] ? 'ya' : 'tidak') : '–', uc: a && !a[3] ? '#B42318' : '#14202E' }; })
    };
  }
}'''
if SITE:
    import re as _re
    body,_n=_re.subn(r'<div style="flex:1 1 190px;min-width:0"><h3 style="margin:0;font-size:13px;font-weight:600">CH per zona \(IDW\)</h3>.*?</table></div>\n','',body,flags=_re.S)
    assert _n==1
    body=body.replace('<h3 style="margin:0;font-size:13px;font-weight:600">CH stasiun ARR</h3>','<h3 style="margin:0;font-size:13px;font-weight:600">CH per stasiun ARR</h3>')
    # year filter (2025/2026)
    years=f"""<div role="group" aria-label="Pilih tahun" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px;margin-top:10px"><span style="font-size:12px;color:#5A6675;margin-right:4px">Tahun</span>
<sc-for list="{{{{years}}}}" as="b" hint-placeholder-count="4">
<button type="button" onClick="{{{{b.pick}}}}" style="{mbtn};min-width:60px">{{{{b.t}}}}</button>
</sc-for>
</div>"""
    assert body.count(months)==1
    body=body.replace(months,years+months)
    for a,b_ in [('curah hujan bulanan IDW 2026','curah hujan bulanan IDW {{yr}}'),('2026-12-07 Peta Curah Hujan Bulanan IDW DAS Poso 2026.gpkg','2026-12-07 Peta Curah Hujan Bulanan IDW DAS Poso {{yr}}.gpkg')]:
        assert body.count(a)==1; body=body.replace(a,b_)
    GX={y_:json.load(open(SRC_D+f'/geo{y_}.json')) for y_ in ('2023','2024','2025')}
    for g_ in GX.values(): assert [z['n'] for z in g_['zones']]==[z['n'] for z in G['zones']]
    def yd(g):
        bl=[]; arr={}
        for mk_,a_ in g['arr'].items():
            nd=next(iter(a_.values()))[2]
            arr[mk_]={s_:a_.get(s_,[None,0,nd,0]) for s_ in ['Tentena','Salukaia','Panjo','Mayasari','Tindoli','Sulewana','Pandiri']}
        for b in g['bulan']:
            b=dict(b); k=b.get('ket') or ''
            if k.startswith('Tidak dipakai'):
                un=[s_ for s_,v in arr[str(b['m'])].items() if not v[3]]
                k='ARR '+', '.join(un)+' tidak dipakai — '+k.split(':',1)[1].strip()
            b['ket']=k; bl.append(b)
        return {'cls':g['cls'],'iso':g['iso'],'zch':g['zch'],'bulan':bl,'arr':arr}
    JSY=json.dumps({'2023':yd(GX['2023']),'2024':yd(GX['2024']),'2025':yd(GX['2025']),'2026':yd(G),'zones':[[z['n'],z['luas']] for z in G['zones']]},separators=(',',':'))
    script=script.replace("const G = "+JS+";","const GY = "+JSY+";\n    const { y } = this.state; const G = Object.assign({ zones: GY.zones }, GY[y]);")
    script=script.replace("this.state = { m: 11 };","this.state = { y: '2026', m: 11 };")
    script=script.replace("    return {\n      months,","    const years = ['2023', '2024', '2025', '2026'].map((t) => ({ t, pick: () => this.setState({ y: t }), bg: y === t ? '#1F6FB2' : '#fff', fg: y === t ? '#fff' : '#14202E', bd: y === t ? '#1F6FB2' : '#C9D1DA' }));\n    return {\n      yr: y, years, months,")
    script=script.replace("c: a ? f(a[0], 1) : '–'","c: a && a[0] != null ? f(a[0], 1) : '–'")
    assert 'a[0] != null' in script
    assert 'GY[y]' in script and "y: '2026'" in script and 'yr: y' in script

    import common as _cm
    A=_cm.ALAT
    kp=('<div style="border-top:1px solid #E6EAEF;padding-top:10px">'
        '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px;align-items:baseline"><h3 style="margin:0;font-size:13px;font-weight:600">Kalibrasi alat · {{ks.nama}}</h3><span style="font-size:11px;color:#5A6675">klik label pin di peta</span></div>'
        '<div style="display:flex;flex-direction:column;gap:8px;margin-top:8px"><sc-for list="{{ks.items}}" as="k" hint-placeholder-count="3">'
        '<div style="display:flex;gap:8px;font-size:12px;line-height:1.45"><span style="flex:none;width:8px;height:8px;margin-top:5px;border-radius:50%;background:{{k.dot}}"></span>'
        '<div style="min-width:0"><b>{{k.a}}</b> <span style="display:inline-block;padding:1px 7px;border-radius:10px;font-size:11px;font-weight:600;background:{{k.bg}};color:{{k.fg}};white-space:nowrap">{{k.st}}</span><br><span style="color:#5A6675">{{k.t}} · {{k.h}}</span></div></div>'
        '</sc-for></div>'
        '<p style="margin:8px 0 0;font-size:11px;color:#5A6675;line-height:1.45">Titik di label pin: <span style="color:#2E7D4F">●</span> semua alat baik · <span style="color:#B7791F">●</span> sebagian perlu koreksi / kalibrasi ulang · <span style="color:#8A95A3">●</span> belum ada data kalibrasi. Detail 16 sertifikat ada di <a href="#kalibrasi" style="color:#1F6FB2">bawah peta</a>.</p></div>')
    anchor='<div style="border-top:1px solid #E6EAEF;padding-top:10px">\n<h3 style="margin:0;font-size:13px;font-weight:600">Legenda</h3>'
    assert body.count(anchor)==1; body=body.replace(anchor,kp+'\n'+anchor)
    kalCard=(h2('Kalibrasi peralatan telemetri','<span style="font-size:12px;color:#5A6675">sumber: Drive "Data kalibrasi telemetri" · 16 sertifikat 2023–2026</span>')
        +A['calF']+A['calS']+A['calT']+A['mv']+A['spec'])
    body=body.replace('<!--BOT-->','').replace('<!--/BOT-->','')
    # legenda pindah ke bawah peta (kartu kiri) supaya selalu terlihat
    lg0=body.index('<div style="border-top:1px solid #E6EAEF;padding-top:10px">\n<h3 style="margin:0;font-size:13px;font-weight:600">Legenda</h3>')
    lg1=body.index('<div style="border-top:1px solid #E6EAEF;padding-top:10px">\n<h3 style="margin:0;font-size:13px;font-weight:600">Di luar extent')
    legBlk=body[lg0:lg1]; body=body[:lg0]+body[lg1:]
    cap='<p style="margin:10px 0 0;font-size:12px;color:#5A6675;line-height:1.5">Layer dari'
    assert body.count(cap)==1
    body=body.replace(cap,legBlk.replace('padding-top:10px">','padding-top:10px;margin-top:12px">',1)+cap)
    body=body+'\n<section class="card" id="kalibrasi" style="scroll-margin-top:16px">\n'+kalCard+'\n</section>'
    body=body.replace('overlay 18 stasiun telemetri','overlay 18 stasiun telemetri &amp; status kalibrasi alat')
    KJ=json.dumps({f'p{i}':{'n':n,'it':[{'a':a,'t':t,'k':kk,'st':stx,'h':h} for a,t,kk,stx,h in it]} for i,(n,_,it) in enumerate(KAL)},separators=(',',':'),ensure_ascii=False)
    script=script.replace("this.state = { y: '2026', m: 11 };","this.state = { y: '2026', m: 11, k: 'p1' };")
    script=script.replace("      yr: y, years, months,","""      yr: y, years, months, pk, pb, ks,""")
    script=script.replace("    const years = ['2023'","""    const KAL = """+KJ+""", KC = { ok: ['#E7F3EC', '#1E5C38', '#2E7D4F'], warn: ['#FBF3E4', '#6B4410', '#B7791F'], bad: ['#FBE9E7', '#9A1C12', '#B42318'], na: ['#EEF1F4', '#3D4A59', '#8A95A3'] };
    const sk = this.state.k, pk = {}, pb = {};
    Object.keys(KAL).forEach((id) => { pk[id] = () => this.setState({ k: id }); pb[id] = id === sk ? '0 0 0 3px #1F6FB2' : 'none'; });
    const ks = { nama: KAL[sk].n, items: KAL[sk].it.map((o) => ({ a: o.a, t: o.t, h: o.h, st: o.st, bg: KC[o.k][0], fg: KC[o.k][1], dot: KC[o.k][2] })) };
    const years = ['2023'""",1)
    assert 'pk, pb, ks' in script and 'const KAL' in script
open(_os.path.join(SRC,'_design')+'/PetaDAS.dc.html','w').write(page('Peta DAS',body,script,h=1800,act='PetaDAS'))
print('ok')
