import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
import sys,json;sys.path.insert(0,SRC)
from common import *
import datetime
D=json.load(open(SRC_D+'/data.json'))
mid=[(datetime.date(2026,m,15)-datetime.date(2026,1,1)).days for m in range(1,13)]
ML=''.join(f'<text x="{44+d*640/365:.1f}" y="290">{n}</text>' for d,n in zip(mid,['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']))
yb='''<div style="display:flex;gap:4px;background:#F3F5F7;padding:4px;border-radius:8px" role="group" aria-label="Filter tahun">
<sc-for list="{{years}}" as="y" hint-placeholder-count="4">
<button type="button" onClick="{{y.pick}}" style="min-height:40px;padding:0 12px;border:none;border-radius:6px;background:{{y.bg}};color:{{y.fg}};font:inherit;font-size:13px;font-weight:500;cursor:pointer">{{y.y}}</button>
</sc-for>
</div>'''
left=f'''<div style="display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px;align-items:center"><div><h2 style="margin:0;font-size:16px;font-weight:600">Grafik Elevasi Danau Poso · {{{{yr}}}}</h2><div style="font-size:12px;color:#5A6675;margin-top:2px">{leg([('width:14px;height:3px;background:#1F6FB2','Tahun terpilih'),('width:14px;height:2px;background:#C9D1DA','Tahun lain'),('width:14px;border-top:2px dashed #B42318','Batas atas 512,20 / WLO 510,10')])}</div></div>{yb}</div>
<svg role="img" aria-label="Grafik elevasi harian Danau Poso tahun terpilih dibanding tahun lain" viewBox="0 0 700 300" style="width:100%;height:auto;margin-top:12px;font-family:'IBM Plex Mono',monospace">
<g stroke="#E6EAEF"><line x1="44" x2="684" y1="16" y2="16"></line><line x1="44" x2="684" y1="78" y2="78"></line><line x1="44" x2="684" y1="140" y2="140"></line><line x1="44" x2="684" y1="202" y2="202"></line><line x1="44" x2="684" y1="264" y2="264"></line></g>
<g font-size="12" fill="#5A6675" text-anchor="end"><text x="38" y="20">513</text><text x="38" y="82">512</text><text x="38" y="144">511</text><text x="38" y="206">510</text><text x="38" y="268">509</text></g>
<rect x="44" y="65.6" width="640" height="130.2" fill="#E7F3EC" opacity=".55"></rect>
<line x1="44" x2="684" y1="65.6" y2="65.6" stroke="#B42318" stroke-width="1.5" stroke-dasharray="5 4"></line>
<line x1="44" x2="684" y1="195.8" y2="195.8" stroke="#B42318" stroke-width="1.5" stroke-dasharray="5 4"></line>
<path d="{{{{c.others}}}}" fill="none" stroke="#C9D1DA" stroke-width="1.2"></path>
<path d="{{{{c.sel}}}}" fill="none" stroke="#1F6FB2" stroke-width="2.2" stroke-linejoin="round"></path>
<circle cx="{{{{c.lx}}}}" cy="{{{{c.ly}}}}" r="4.5" fill="#1F6FB2" stroke="#fff" stroke-width="2"></circle>
<g font-size="11" fill="#9A1C12"><text x="48" y="60">Batas atas operasi 512,20</text><text x="48" y="211">WLO (batas bawah) 510,10</text></g>
<g font-size="12" fill="#5A6675" text-anchor="middle">{ML}</g>
</svg>
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:8px;font-size:12px;color:#5A6675">
<div>Maks {{{{yr}}}}<br><b style="{MONO};font-size:16px;color:#14202E">{{{{s.max}}}}</b> · {{{{s.maxD}}}}</div>
<div>Min {{{{yr}}}}<br><b style="{MONO};font-size:16px;color:#14202E">{{{{s.min}}}}</b> · {{{{s.minD}}}}</div>
<div>Rata-rata<br><b style="{MONO};font-size:16px;color:#14202E">{{{{s.avg}}}}</b> mdpl · {{{{s.n}}}} hari data</div>
</div>'''
def kpi(lbl,val,unit,sub,icon,vc='#14202E'):
    return f'''<div style="border:1px solid #E6EAEF;border-radius:10px;padding:16px;display:flex;flex-direction:column;gap:6px">
<div style="display:flex;align-items:center;gap:8px;font-size:13px;color:#5A6675;font-weight:500"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#1F6FB2" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{icon}</svg>{lbl}</div>
<div style="{MONO};font-size:30px;font-weight:500;line-height:1.1;color:{vc}">{val}</div>
<div style="font-size:12px;color:#5A6675">{unit}</div>
<div style="font-size:12px;color:#14202E;border-top:1px solid #E6EAEF;padding-top:6px">{sub}</div>
</div>'''
right=h2('Kondisi Hari Ini','<span style="font-size:12px;color:#5A6675">data 13 Des 2026</span>')+f'''
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;flex:1">
{kpi('Elevasi hari ini','{{k.el}}','mdpl · Danau Poso','{{k.dEl}} cm dari kemarin','<path d="M2 12c2-2 4-2 6 0s4 2 6 0 4-2 6 0"></path><path d="M12 3v6M9 6l3 3 3-3"></path>','#9A1C12')}
{kpi('Inflow','{{k.inf}}','m³/s','Rata-rata Des {{k.infM}}','<path d="M5 12h14M13 6l6 6-6 6"></path>')}
{kpi('Outflow','{{k.out}}','m³/s','Rata-rata Des {{k.outM}}','<path d="M19 12H5M11 6l-6 6 6 6"></path>')}
{kpi('Curah hujan DAS','{{k.ch}}','mm / 24 jam','Kumulatif Des {{k.chM}} mm','<path d="M20 16.6A5 5 0 0 0 18 7h-1.3A8 8 0 1 0 4 15.3"></path><path d="M8 19v2M12 21v2M16 19v2"></path>')}
</div>'''
rows=''.join(f'<tr><th scope="row" style="text-align:left;font-weight:{600 if j==6 else 500};font-family:\'IBM Plex Sans\',sans-serif">{{{{r{j}.d}}}}</th><td>{{{{r{j}.ch}}}}</td><td>{{{{r{j}.el}}}}</td><td>{{{{r{j}.dEl}}}}</td><td>{{{{r{j}.inf}}}}</td><td>{{{{r{j}.out}}}}</td><td>{{{{r{j}.bal}}}}</td></tr>\n' for j in range(7))
bot=h2('Data 7 Hari Terakhir','<span style="font-size:12px;color:#5A6675">rata-rata harian · CH DAS terbobot Thiessen</span>')+f'''
<div style="overflow-x:auto;margin-top:12px">
<table class="t" style="min-width:680px">
<thead><tr><th scope="col" style="width:16%;text-align:left">Tanggal</th><th scope="col" style="width:13%">CH DAS (mm)</th><th scope="col" style="width:15%">Elevasi (mdpl)</th><th scope="col" style="width:13%">ΔElevasi (cm)</th><th scope="col" style="width:14%">Inflow (m³/s)</th><th scope="col" style="width:14%">Outflow (m³/s)</th><th scope="col" style="width:15%">I − O (m³/s)</th></tr></thead>
<tbody style="{MONO}">
{rows}</tbody>
<tfoot style="{MONO}"><tr><th scope="row" style="text-align:left;font-family:'IBM Plex Sans',sans-serif">Rata-rata 7 hari</th><td>{{{{a.ch}}}}</td><td>{{{{a.el}}}}</td><td>{{{{a.dEl}}}}</td><td>{{{{a.inf}}}}</td><td>{{{{a.out}}}}</td><td>{{{{a.bal}}}}</td></tr></tfoot>
</table>
</div>
<p style="margin:10px 0 0;font-size:12px;color:#5A6675">Inflow dihitung balik dari neraca: I = ΔS/Δt + O, dengan S dari kurva tampungan danau + lokal. Evaporasi Desember belum tersedia. Sumber: 01. Analisa Hidrologi Base.xlsx.</p>'''
status='<div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;background:#FBE9E7;border:1px solid #E3A59E;color:#9A1C12;padding:10px 14px;border-radius:8px;font-size:14px"><span style="width:10px;height:10px;border-radius:50%;background:#B42318"></span><b>Status: KRITIS RENDAH</b><span>Elevasi {{k.gap}} cm di bawah WLO 510,10</span></div>'
body=head('Dashboard Hidrologi Danau Poso','Data harian 1 Jan 2023 – 13 Des 2026 · PLTA Poso',status)+'\n'+top(left,right)+'\n'+bottom(bot)
if SITE:
    ML2=''.join(f'<text x="{44+d*1040/365:.1f}" y="290">{n}</text>' for d,n in zip(mid,['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']))
    left=left.replace(ML,ML2).replace('viewBox="0 0 700 300"','viewBox="0 0 1100 300"').replace('x2="684"','x2="1084"').replace('width="640"','width="1040"')
    kp=right.replace('repeat(2,minmax(0,1fr));gap:10px;flex:1','repeat(auto-fit,minmax(210px,1fr));gap:12px;margin-top:12px')
    body=head('Dashboard Hidrologi Danau Poso','Data harian 1 Jan 2023 – 13 Des 2026 · PLTA Poso',status)+'\n'+bottom(kp+'<div style="border-top:1px solid #E6EAEF;margin-top:18px;padding-top:18px">'+left+'</div>')+'\n'+bottom(bot)
EL=json.dumps(D['elYear'],separators=(',',':'))
last=json.dumps([r for r in D['base'] if r[0]>='2026-12-01'],separators=(',',':'))
script='''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { yr: '2026' }; }
  data() {
    if (!this._d) this._d = { el: '''+EL+''', dec: '''+last+''' };
    return this._d;
  }
  renderVals() {
    const { el, dec } = this.data();
    const yr = this.state.yr, YRS = Object.keys(el);
    const f = (v, d) => v == null ? '–' : v.toFixed(d).replace('.', ',');
    const sg = (v, d) => (v >= 0 ? '+' : '') + f(v, d);
    const X = (i) => 44 + i * 640 / 365, Y = (v) => 16 + (513 - v) / 4 * 248;
    const path = (a) => a.map((v, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1)).join(' ');
    const sel = el[yr];
    const BL = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const dd = (i) => { const t = new Date(+yr, 0, 1 + i); return t.getDate() + ' ' + BL[t.getMonth()]; };
    let mx = 0, mn = 0; sel.forEach((v, i) => { if (v > sel[mx]) mx = i; if (v < sel[mn]) mn = i; });
    const n = dec.length, L = dec[n - 1], P = dec[n - 2];
    const lbl = (s) => { const p = s.split('-'); return (+p[2]) + ' ' + BL[+p[1] - 1]; };
    const r = {}, a = { ch: 0, el: 0, dEl: 0, inf: 0, out: 0 };
    for (let j = 0; j < 7; j++) {
      const t = dec[n - 7 + j], pv = dec[n - 8 + j], de = (t[2] - pv[2]) * 100;
      r['r' + j] = { d: lbl(t[0]), ch: f(t[1], 1), el: f(t[2], 3), dEl: sg(de, 1), inf: f(t[4], 1), out: f(t[3], 1), bal: sg(t[4] - t[3], 1) };
      a.ch += t[1]; a.el += t[2]; a.dEl += de; a.inf += t[4]; a.out += t[3];
    }
    const avg = (k) => dec.reduce((s, t) => s + t[k], 0) / n;
    return {
      ...r, yr,
      years: YRS.map((y) => ({ y, pick: () => this.setState({ yr: y }), bg: y === yr ? '#14202E' : 'transparent', fg: y === yr ? '#ffffff' : '#14202E' })),
      c: { sel: path(sel), others: YRS.filter((y) => y !== yr).map((y) => path(el[y])).join(' '), lx: X(sel.length - 1).toFixed(1), ly: Y(sel[sel.length - 1]).toFixed(1) },
      s: { max: f(sel[mx], 3), maxD: dd(mx), min: f(sel[mn], 3), minD: dd(mn), avg: f(sel.reduce((p, q) => p + q, 0) / sel.length, 3), n: sel.length },
      k: { el: f(L[2], 3), dEl: sg((L[2] - P[2]) * 100, 1), inf: f(L[4], 1), infM: f(avg(4), 1), out: f(L[3], 1), outM: f(avg(3), 1), ch: f(L[1], 1), chM: f(dec.reduce((s, t) => s + t[1], 0), 1), gap: f((510.1 - L[2]) * 100, 1) },
      a: { ch: f(a.ch / 7, 1), el: f(a.el / 7, 3), dEl: sg(a.dEl / 7, 1), inf: f(a.inf / 7, 1), out: f(a.out / 7, 1), bal: sg((a.inf - a.out) / 7, 1) }
    };
  }
}'''
if SITE:
    import dash_site
    st_,kp_,left_,bot_,up_=dash_site.build(kp,left,bot)
    body=head('Dashboard Hidrologi Danau Poso','{{sub}}',st_)+'\n'+bottom(kp_+'<div style="border-top:1px solid #E6EAEF;margin-top:18px;padding-top:18px">'+left_+'</div>')+'\n'+bottom(bot_)+'\n'+up_
    script=dash_site.SCRIPT
open(_os.path.join(SRC,'_design')+'/Main.dc.html','w').write(page('Dashboard Hidrologi Danau Poso',body,script,h=1100,act='Main'))
