import os as _os, sys as _sys
SRC=_os.path.dirname(_os.path.abspath(__file__))
SRC_D=SRC
# site-only Neraca Air: everything computed in the page from window.HIDRO (Excel bawaan, diganti data upload)
from common import *
SANS="font-family:'IBM Plex Sans',sans-serif"
LO,HI=508.5,512.5
ty=lambda v:16+(HI-v)/(HI-LO)*248
my=lambda v:12+(511.2-v)/2.4*170
BL=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
MD=[31,28,31,30,31,30,31,31,30,31,30,31]

def kp(lbl,val,unit,sub,vc='#14202E'):
    return f'<div style="border:1px solid #E6EAEF;border-radius:8px;padding:10px 12px"><div style="font-size:12px;color:#5A6675">{lbl}</div><div style="{MONO};font-size:20px;font-weight:500;margin-top:2px;color:{vc}">{val}<span style="font-size:12px;color:#5A6675"> {unit}</span></div><div style="font-size:12px;color:#5A6675">{sub}</div></div>'
def kpi(lbl,val,unit,sub,vc='#14202E'):
    return f'<div style="border:1px solid #E6EAEF;border-radius:8px;padding:12px 14px"><div style="font-size:12px;color:#5A6675;font-weight:500">{lbl}</div><div style="{MONO};font-size:22px;font-weight:500;margin-top:4px;color:{vc}">{val}<span style="font-size:12px;color:#5A6675"> {unit}</span></div><div style="font-size:12px;color:#5A6675">{sub}</div></div>'
def slider(i,lbl,val,unit,mn,mxv,h,lo,hi):
    return f'''<div>
<div style="display:flex;justify-content:space-between;font-size:13px"><label for="{i}" style="font-weight:600">{lbl}</label><span style="{MONO}">{val} {unit}</span></div>
<input id="{i}" type="range" min="{mn}" max="{mxv}" step="1" value="{val}" data-on-change="{h}" style="width:100%;accent-color:#1F6FB2;height:28px;margin:4px 0 0">
<div style="display:flex;justify-content:space-between;font-size:11px;color:#5A6675"><span>{lo}</span><span>{hi}</span></div>
</div>'''
chip='<span style="display:inline-block;padding:2px 8px;border-radius:10px;font-size:12px;font-weight:600;background:{{%s.bg}};color:{{%s.fg}};white-space:nowrap">{{%s.t}}</span>'

def build():
    status=('<div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px">'
      '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;background:{{st.bg}};border:1px solid {{st.bd}};color:{{st.fg}};padding:10px 14px;border-radius:8px;font-size:14px">'
      '<span style="width:10px;height:10px;border-radius:50%;background:{{st.dot}}"></span><b>{{st.t}}</b><span>{{st.msg}}</span></div>'
      '<a href="#update-data" style="display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 14px;border:1px solid #1F6FB2;border-radius:8px;color:#1F6FB2;background:#fff;font-size:14px;font-weight:600;text-decoration:none">'
      '<svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 16V4M7 9l5-5 5 5"></path><path d="M4 16v4h16v-4"></path></svg>Update data</a></div>')
    grid='<g stroke="#E6EAEF">'+''.join(f'<line x1="44" x2="684" y1="{ty(v):.1f}" y2="{ty(v):.1f}"></line>' for v in (509,510,511,512))+'</g><g font-size="12" fill="#5A6675" text-anchor="end">'+''.join(f'<text x="38" y="{ty(v)+4:.1f}">{v}</text>' for v in (509,510,511,512))+'</g>'
    ms=[sum(MD[:k]) for k in range(12)]
    tx=lambda i:44+i*640/364
    xl='<g font-size="12" fill="#5A6675" text-anchor="middle">'+''.join(f'<text x="{tx(ms[k]+MD[k]/2):.1f}" y="290">{BL[k]}</text>' for k in range(12))+'</g><g stroke="#E6EAEF">'+''.join(f'<line x1="{tx(ms[k]):.1f}" x2="{tx(ms[k]):.1f}" y1="264" y2="270"></line>' for k in range(1,12))+'</g>'
    elChart=h2('Elevasi Danau Poso {{yr}} · realisasi &amp; rencana ECE',leg([('width:14px;height:3px;background:#1F6FB2','Realisasi s.d. {{lastS}}'),('width:14px;border-top:2px dashed #1F6FB2','Rencana ECE {{planS}}'),('width:10px;height:10px;border-radius:50%;border:1.5px solid #14202E;background:#fff','akhir bulan'),('width:14px;height:10px;background:#E7F3EC','rentang operasi')]))+f'''
<svg role="img" aria-label="Grafik elevasi harian Danau Poso, realisasi dan rencana ECE" viewBox="0 0 700 300" style="width:100%;height:auto;margin-top:12px;font-family:'IBM Plex Mono',monospace">
<rect x="44" y="{ty(512.2):.1f}" width="640" height="{ty(510.1)-ty(512.2):.1f}" fill="#E7F3EC"></rect>
{grid}
<line x1="44" x2="684" y1="{ty(512.2):.1f}" y2="{ty(512.2):.1f}" stroke="#B42318" stroke-dasharray="5 4" stroke-width="1.5"></line>
<line x1="44" x2="684" y1="{ty(510.1):.1f}" y2="{ty(510.1):.1f}" stroke="#B42318" stroke-dasharray="5 4" stroke-width="1.5"></line>
<text x="50" y="{ty(512.2)-5:.1f}" font-size="11" fill="#9A1C12">Batas atas 512,20</text>
<text x="50" y="{ty(510.1)+14:.1f}" font-size="11" fill="#9A1C12">WLO 510,10</text>
<path d="{{{{e.pR}}}}" fill="none" stroke="#1F6FB2" stroke-width="2.5" stroke-linejoin="round"></path>
<path d="{{{{e.pP}}}}" fill="none" stroke="#1F6FB2" stroke-width="2.5" stroke-dasharray="5 4"></path>
<template data-for="e.dots" data-as="d"><circle cx="{{{{d.x}}}}" cy="{{{{d.y}}}}" r="4" fill="#fff" stroke="#14202E" stroke-width="1.5"><title>{{{{d.t}}}}</title></circle></template>
<text x="{{{{e.mxX}}}}" y="{{{{e.mxY}}}}" font-size="12" fill="#14202E" text-anchor="middle">maks {{{{e.mxV}}}}</text>
<text x="{{{{e.mnX}}}}" y="{{{{e.mnY}}}}" font-size="12" fill="#14202E" text-anchor="middle">min {{{{e.mnV}}}}</text>
{xl}
<text x="690" y="12" font-size="11" fill="#5A6675" text-anchor="end">mdpl</text>
</svg>'''
    qy=lambda v:184-v/300*168
    fg='<g stroke="#EEF1F4">'+''.join(f'<line x1="44" x2="684" y1="{qy(v):.1f}" y2="{qy(v):.1f}"></line>' for v in (50,150,250))+'</g><g stroke="#DDE2E8">'+''.join(f'<line x1="44" x2="684" y1="{qy(v):.1f}" y2="{qy(v):.1f}"></line>' for v in (100,200,300))+'</g><line x1="44" x2="684" y1="184" y2="184" stroke="#8A96A3"></line><g font-size="12" fill="#5A6675" text-anchor="end">'+''.join(f'<text x="38" y="{qy(v)+4:.1f}">{v}</text>' for v in (0,100,200,300))+'</g>'
    flowChart='<div style="border-top:1px solid #E6EAEF;margin-top:18px;padding-top:18px">'+h2('Inflow &amp; outflow bulanan {{yr}}',leg([('width:10px;height:10px;border:1.5px solid #5B8DB8;background:#fff;border-radius:2px','Inflow rencana ({{sc}})'),('width:10px;height:10px;background:#1F6FB2;border-radius:2px','Inflow realisasi'),('width:10px;height:10px;background:#C2621A;border-radius:2px','Outflow realisasi')]))+f'''
<svg role="img" aria-label="Grafik batang inflow rencana, inflow realisasi dan outflow realisasi per bulan" viewBox="0 0 700 212" style="width:100%;height:auto;margin-top:10px;font-family:'IBM Plex Mono',monospace">
{fg}
<template data-for="bars" data-as="b"><rect x="{{{{b.x}}}}" y="{{{{b.y}}}}" width="13" height="{{{{b.h}}}}" rx="2" fill="{{{{b.fill}}}}" stroke="{{{{b.st}}}}" stroke-width="1.5" opacity="{{{{b.op}}}}"><title>{{{{b.t}}}}</title></rect></template>
<g font-size="12" fill="#5A6675" text-anchor="middle"><template data-for="xl" data-as="l"><text x="{{{{l.x}}}}" y="204">{{{{l.t}}}}</text></template></g>
<text x="690" y="12" font-size="11" fill="#5A6675" text-anchor="end">m³/s</text>
</svg>
<p style="margin:6px 0 0;font-size:12px;color:#5A6675;line-height:1.5">{{{{flowNote}}}} Inflow = net inflow hasil balik neraca (ΔS/Δt + outflow), evaporasi sudah termasuk.</p></div>'''
    btn='min-height:40px;border-radius:8px;border:1px solid {{p.bd}};background:{{p.bg}};color:{{p.fg}};font:inherit;font-size:12px;cursor:pointer;line-height:1.2;padding:4px 6px'
    mg='<g stroke="#E6EAEF">'+''.join(f'<line x1="40" x2="320" y1="{my(v):.1f}" y2="{my(v):.1f}"></line>' for v in (509,509.5,510,510.5,511))+'</g><g font-size="9" fill="#5A6675" text-anchor="end">'+''.join(f'<text x="35" y="{my(v)+4:.1f}">'+f'{v:.1f}'.replace('.',',')+'</text>' for v in (509,509.5,510,510.5,511))+'</g>'
    right=h2('Simulasi {{m.span}}','<span style="font-size:12px;color:#5A6675">{{m.nd}} hari · mulai El {{m.el0}}</span>')+f'''
<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px">
<template data-for="presets" data-as="p"><button type="button" data-on-click="p.pick" style="{btn}"><b>{{{{p.id}}}}</b><br><span style="font-size:11px">{{{{p.lbl}}}}</span></button></template>
</div>
'''+slider('qin','Inflow rata-rata','{{qin}}','m³/s',0,400,'onIn','0','400')+slider('qout','Outflow (turbin)','{{qout}}','m³/s',0,200,'onOut','0','200 (± 3 unit)')+f'''
<svg role="img" aria-label="Grafik elevasi bulan lalu sampai akhir tahun dengan hasil simulasi" viewBox="0 0 330 205" style="width:100%;height:auto;font-family:'IBM Plex Mono',monospace">
{mg}
<line x1="40" x2="320" y1="{my(510.1):.1f}" y2="{my(510.1):.1f}" stroke="#B42318" stroke-dasharray="5 4" stroke-width="1.5"></line>
<text x="44" y="{my(510.1)-5:.1f}" font-size="9" fill="#9A1C12">WLO 510,10</text>
<line x1="{{{{m.vx}}}}" x2="{{{{m.vx}}}}" y1="12" y2="182" stroke="#C9D1DA"></line>
<path d="{{{{m.pR}}}}" fill="none" stroke="#1F6FB2" stroke-width="2.5" stroke-linejoin="round"></path>
<path d="{{{{m.pE}}}}" fill="none" stroke="#5A6675" stroke-width="1.5" stroke-dasharray="3 3"></path>
<path d="{{{{m.path}}}}" fill="none" stroke="#C2621A" stroke-width="2.5" stroke-linejoin="round"></path>
<g font-size="9" fill="#5A6675"><text x="40" y="198">{{{{m.x0}}}}</text><text x="{{{{m.x1x}}}}" y="198" text-anchor="middle">{{{{m.x1}}}}</text><text x="320" y="198" text-anchor="end">31 Des</text></g>
</svg>
'''+leg([('width:14px;height:3px;background:#1F6FB2','realisasi'),('width:14px;border-top:2px dashed #5A6675','rencana ECE'),('width:14px;height:3px;background:#C2621A','simulasi')])+f'''
<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px">
{kp('Elevasi 31 Des','{{m.el}}','mdpl','{{m.gap}}','{{m.elC}}')}
{kp('Energi {{m.mon}}','{{m.gwh}}','GWh','capaian ECE {{m.pct}}% dari {{m.tgt}}','{{m.pctC}}')}
</div>'''
    TH=lambda t,w,a='r':f'<th scope="col" style="width:{w}%;{"text-align:left" if a=="l" else ""}">{t}</th>'
    bot=h2('Neraca air bulanan {{yr}} · ECE skenario {{sc}}','<span style="font-size:12px;color:#5A6675">sumber: {{srcN}}</span>')+f'''
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin-top:12px">
{kpi('ECE {{yr}}','{{K.ece}}','GWh','rata-rata {{K.eceM}} GWh/bulan')}
{kpi('Realisasi {{K.rLbl}}','{{K.real}}','GWh','{{K.rSub}}')}
{kpi('Inflow realisasi rata-rata','{{K.inR}}','m³/s','rencana {{K.scl}} {{K.inP}} m³/s')}
{kpi('ΔS 31 Des {{K.y0}} → 31 Des','{{K.dS}}','juta m³','{{K.dSs}}','{{K.dSc}}')}
</div>
<div style="overflow-x:auto;margin-top:14px">
<table class="t" style="min-width:940px">
<thead><tr>{TH('Bulan',6,'l')}{TH('ECE (GWh)',7)}{TH('Realisasi (GWh)',9)}{TH('Capaian',8,'l')}{TH('Inflow rencana (m³/s)',9)}{TH('Inflow realisasi (m³/s)',9)}{TH('Outflow realisasi (m³/s)',9)}{TH('ΔS (juta m³)',8)}{TH('El akhir (mdpl)',9)}{TH('ΔEl (cm/hari)',8)}{TH('Status',8,'l')}</tr></thead>
<tbody style="{MONO}"><template data-for="rows" data-as="r"><tr><th scope="row" style="text-align:left;font-weight:500;{SANS}">{{{{r.b}}}}</th><td>{{{{r.ece}}}}</td><td>{{{{r.real}}}}</td><td style="text-align:left;{SANS}">{chip % ('r.pc','r.pc','r.pc')}</td><td>{{{{r.inP}}}}</td><td>{{{{r.inR}}}}</td><td>{{{{r.out}}}}</td><td>{{{{r.dS}}}}</td><td style="color:{{{{r.elC}}}}">{{{{r.el}}}}</td><td style="color:{{{{r.dElC}}}}">{{{{r.dEl}}}}</td><td style="text-align:left;{SANS}">{chip % ('r.st','r.st','r.st')}</td></tr></template></tbody>
<tfoot style="{MONO}"><tr><th scope="row" style="text-align:left;{SANS}">{{{{yr}}}}</th><td>{{{{T.ece}}}}</td><td>{{{{T.real}}}}</td><td style="text-align:left;{SANS}">{chip % ('T.pc','T.pc','T.pc')}</td><td>{{{{T.inP}}}}</td><td>{{{{T.inR}}}}</td><td>–</td><td>{{{{T.dS}}}}</td><td>{{{{T.el}}}}</td><td>{{{{T.dEl}}}}</td><td></td></tr></tfoot>
</table>
</div>
<p style="margin:10px 0 0;font-size:12px;color:#5A6675;line-height:1.55">{{{{tNote}}}} ΔS dihitung dari kurva tampungan gabungan (danau + lokal). Energi = outflow ÷ 27,04 (m³/s per GWh/hari).</p>'''
    body=head('Neraca Air Danau Poso','{{sub}}',status)+'\n'+top(elChart+flowChart,right)+'\n'+bottom(bot)
    body=body.replace('<!--BOT-->','').replace('<!--/BOT-->','')  # tabel bulanan lebar penuh
    return body

SCRIPT=r'''class Component extends DCLogic {
  constructor(p) { super(p); this.state = { qin: null, qout: null, key: '' }; }
  renderVals() {
    const H = window.HIDRO, N = H.nb, B = H.base, KONV = 27.04, WLO = 510.1;
    const BL = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const fx = (v, d) => { if (v == null || isNaN(v)) return '–'; const s = Math.abs(v).toFixed(d).split('.'); return (v < 0 ? '−' : '') + s[0].replace(/\B(?=(\d{3})+(?!\d))/g, '.') + (s[1] ? ',' + s[1] : ''); };
    const sg = (v, d) => v == null || isNaN(v) ? '–' : (v >= 0 ? '+' : '') + fx(v, d);
    const C = N.curve;
    const S = (el) => { for (let k = 1; k < C.length; k++) if (el <= C[k][0] || k === C.length - 1) return C[k - 1][1] + (el - C[k - 1][0]) / (C[k][0] - C[k - 1][0]) * (C[k][1] - C[k - 1][1]); };
    const E = (s) => { for (let k = 1; k < C.length; k++) if (s <= C[k][1] || k === C.length - 1) return C[k - 1][0] + (s - C[k - 1][1]) / (C[k][1] - C[k - 1][1]) * (C[k][0] - C[k - 1][0]); };
    const sim = N.sim, yr = sim[0][0].slice(0, 4), Y = +yr;
    const doy = (s) => Math.round((Date.UTC(+s.slice(0, 4), +s.slice(5, 7) - 1, +s.slice(8, 10)) - Date.UTC(+s.slice(0, 4), 0, 1)) / 864e5);
    const lb = (s, y) => { const p = s.split('-'); return (+p[2]) + ' ' + BL[+p[1] - 1] + (y ? ' ' + p[0] : ''); };
    const RE = sim.filter((r) => r[4] === 'REAL'), PL = sim.filter((r) => r[4] !== 'REAL');
    const L = RE.length ? RE[RE.length - 1] : sim[0];
    const cm = +L[0].slice(5, 7) - 1, dL = +L[0].slice(8, 10);
    const dim = (m) => new Date(Date.UTC(Y, m + 1, 0)).getUTCDate();
    const daysY = doy(yr + '-12-31');
    // --- elevation chart
    const LO = 508.5, HI = 512.5, ty = (v) => 16 + (HI - Math.max(LO - 0.2, Math.min(HI + 0.2, v))) / (HI - LO) * 248, tx = (i) => 44 + i * 640 / daysY;
    const pth = (A) => A.map((r, k) => (k ? 'L' : 'M') + tx(doy(r[0])).toFixed(1) + ' ' + ty(r[3]).toFixed(1)).join(' ') || 'M0 0';
    let mx = RE[0] || L, mn = RE[0] || L; RE.forEach((r) => { if (r[3] > mx[3]) mx = r; if (r[3] < mn[3]) mn = r; });
    const dots = N.ece.map((e, k) => { const d = yr + '-' + String(k + 1).padStart(2, '0') + '-' + String(dim(k)).padStart(2, '0'); return e.elEnd == null ? null : { x: tx(doy(d)).toFixed(1), y: ty(e.elEnd).toFixed(1), t: 'Akhir ' + BL[k] + ': ' + fx(e.elEnd, 3) + ' mdpl' + (k >= cm ? ' (rencana)' : '') }; }).filter(Boolean);
    // --- monthly flows
    const outM = BL.map((_, k) => { const p = yr + '-' + String(k + 1).padStart(2, '0'), a = B.filter((r) => r[0].slice(0, 7) === p && r[3] != null && r[0] <= L[0]); return a.length ? a.reduce((s, r) => s + r[3], 0) / a.length : null; });
    const qy = (v) => 184 - Math.min(v, 300) / 300 * 168, gw = 640 / 12, bars = [];
    N.ece.forEach((e, k) => {
      const x0 = 44 + k * gw + 5, op = k === cm ? '0.55' : '1', show = k <= cm;
      [[e.inPlan, '#fff', '#5B8DB8', 'inflow rencana', true], [e.inReal, '#1F6FB2', 'none', 'inflow realisasi', show], [outM[k], '#C2621A', 'none', 'outflow realisasi', show]].forEach((b, j) => {
        if (b[0] == null || !b[4]) return;
        bars.push({ x: (x0 + j * 14.5).toFixed(1), y: qy(b[0]).toFixed(1), h: Math.max(184 - qy(b[0]), 0.5).toFixed(1), fill: b[1], st: b[2], op, t: BL[k] + ' ' + b[3] + ' ' + fx(b[0], 1) + ' m³/s' });
      });
    });
    const xl = BL.map((b, k) => ({ x: (44 + (k + 0.5) * gw).toFixed(1), t: b + (k === cm ? '*' : '') }));
    // --- simulation to 31 Des
    const e0 = N.ece[cm] || {}, pIn = Math.round(e0.inPlan || 0), pOut = Math.round(e0.turb || 0);
    const key = L[0] + '|' + pIn + '|' + pOut;
    if (this.state.key !== key) { this.state.key = key; this.state.qin = pIn; this.state.qout = pOut; }
    const { qin, qout } = this.state;
    const EL0 = L[3], ND = Math.max(0, daysY - doy(L[0]));
    const m0 = cm > 0 ? cm - 1 : 0, w0 = doy(yr + '-' + String(m0 + 1).padStart(2, '0') + '-01'), WN = daysY - w0;
    const mxx = (i) => 40 + (i - w0) * 280 / WN, myy = (v) => 12 + (511.2 - Math.max(508.8, Math.min(511.2, v))) / 2.4 * 170;
    const RE2 = RE.filter((r) => doy(r[0]) >= w0);
    const pR2 = RE2.map((r, k) => (k ? 'L' : 'M') + mxx(doy(r[0])).toFixed(1) + ' ' + myy(r[3]).toFixed(1)).join(' ') || 'M0 0';
    const pE2 = 'M' + mxx(doy(L[0])).toFixed(1) + ' ' + myy(EL0).toFixed(1) + ' ' + PL.map((r) => 'L' + mxx(doy(r[0])).toFixed(1) + ' ' + myy(r[3]).toFixed(1)).join(' ');
    let s = S(EL0), el = EL0, p = 'M' + mxx(doy(L[0])).toFixed(1) + ' ' + myy(EL0).toFixed(1);
    for (let d = 1; d <= ND; d++) { s += (qin - qout) * 86400; el = E(s); p += ' L' + mxx(doy(L[0]) + d).toFixed(1) + ' ' + myy(el).toFixed(1); }
    const rem = dim(cm) - dL, pr = N.prod[cm] || {}, gwh = (pr.real || 0) + qout * rem / KONV, tgt = e0.ece || 0, pct = tgt ? gwh / tgt * 100 : 0;
    const need = ND ? (S(WLO) - S(EL0)) / (ND * 86400) : 0, reqQ = Math.max(0, Math.floor(pIn - need));
    const mk = (id, lbl, a, b) => { const on = qin === a && qout === b; return { id, lbl, pick: () => this.setState({ qin: a, qout: b }), bg: on ? '#1F6FB2' : '#fff', fg: on ? '#fff' : '#14202E', bd: on ? '#1F6FB2' : '#C9D1DA' }; };
    const nx = new Date(Date.UTC(+L[0].slice(0, 4), +L[0].slice(5, 7) - 1, +L[0].slice(8, 10) + 1)), nxS = nx.getUTCDate() + ' ' + BL[nx.getUTCMonth()];
    // --- table
    const CH = { ok: ['#E7F3EC', '#1E5C38'], bad: ['#FBE9E7', '#9A1C12'], warn: ['#FBF3E4', '#6B4410'], info: ['#E3EEF8', '#174F80'], na: ['#EEF1F4', '#3D4A59'] };
    const ch = (t, k) => ({ t, bg: CH[k][0], fg: CH[k][1] });
    let prev = N.el0; const rows = [];
    N.ece.forEach((e, k) => {
      const pd = N.prod[k] || {}, dS = e.elEnd != null && prev != null ? (S(e.elEnd) - S(prev)) / 1e6 : null, cur = k === cm, fut = k > cm;
      const pc = pd.real && pd.plan && !fut ? pd.real / pd.plan * 100 : null;
      rows.push({ b: BL[k] + (cur ? '*' : ''), ece: fx(e.ece, 0), real: fut ? '–' : fx(pd.real, 1), pc: pc == null ? ch('–', 'na') : ch(fx(pc, 0) + '%', pc >= 95 ? 'ok' : pc >= 80 ? 'warn' : 'bad'),
        turb: fx(e.turb, 1), inP: fx(e.inPlan, 0), inR: fut ? '–' : fx(e.inReal, 1), out: fx(outM[k], 1), dS: fx(dS, 1), el: fx(e.elEnd, 3) + (k >= cm ? '*' : ''), elC: e.elEnd != null && e.elEnd < WLO ? '#B42318' : '#14202E',
        dEl: e.dEl == null ? '–' : (e.dEl >= 0 ? '+' : '') + fx(e.dEl, 2), dElC: e.dEl != null && e.dEl >= 0 ? '#2E7D4F' : '#B42318',
        st: cur ? ch('Berjalan', 'info') : fut ? ch('Rencana', 'na') : e.elEnd < WLO ? ch('Di bawah WLO', 'bad') : e.elEnd > 512.2 ? ch('Di atas batas', 'warn') : ch('Normal', 'ok') });
      if (e.elEnd != null) prev = e.elEnd;
    });
    const sum = (a) => a.reduce((x, y) => x + (y || 0), 0), av = (a) => { const v = a.filter((x) => x != null); return v.length ? sum(v) / v.length : null; };
    const totE = sum(N.ece.map((e) => e.ece)), totR = sum(N.prod.map((q) => q.real)), lastEl = N.ece[11] && N.ece[11].elEnd;
    const dSy = lastEl != null ? (S(lastEl) - S(N.el0)) / 1e6 : null;
    const done = N.prod.slice(0, cm), rDone = sum(done.map((q) => q.real)), pDone = sum(done.map((q) => q.plan));
    const inR = av(N.ece.slice(0, cm + 1).map((e) => e.inReal)), inP = av(N.ece.map((e) => e.inPlan));
    const tp = totE ? totR / totE * 100 : null;
    const gap = (EL0 - WLO) * 100, back = PL.find((r) => r[3] >= WLO);
    const st = EL0 < WLO ? { bg: '#FBE9E7', bd: '#F1B8B0', fg: '#9A1C12', dot: '#B42318', t: 'El ' + lb(L[0]) + ' ' + fx(EL0, 3), msg: fx(-gap, 0) + ' cm di bawah WLO · rencana ECE ' + (back ? 'kembali ke WLO ' + lb(back[0]) : 'tidak kembali ke WLO s.d. 31 Des') }
      : { bg: '#E8F5EC', bd: '#9BCFAE', fg: '#1E6B3A', dot: '#2E7D4F', t: 'El ' + lb(L[0]) + ' ' + fx(EL0, 3), msg: fx(gap, 0) + ' cm di atas WLO' };
    return {
      yr, sc: N.sc, st, srcN: H.srcN,
      sub: 'ECE ' + yr + ' PLN UIP3B Sulawesi – PT Poso Energy · skenario ' + N.sc + ' · realisasi s.d. ' + lb(L[0]) + (ND ? ', rencana ' + nxS + '–31 Des' : ''),
      lastS: lb(L[0]), planS: ND ? nxS + '–31 Des' : '–',
      e: { pR: pth(RE), pP: PL.length ? 'M' + tx(doy(L[0])).toFixed(1) + ' ' + ty(L[3]).toFixed(1) + ' ' + PL.map((r) => 'L' + tx(doy(r[0])).toFixed(1) + ' ' + ty(r[3]).toFixed(1)).join(' ') : 'M0 0', dots,
           mxX: tx(doy(mx[0])).toFixed(1), mxY: (ty(mx[3]) - 10).toFixed(1), mxV: fx(mx[3], 2), mnX: tx(doy(mn[0])).toFixed(1), mnY: (ty(mn[3]) + 20).toFixed(1), mnV: fx(mn[3], 2) },
      bars, xl, flowNote: '* ' + BL[cm] + ' = rata-rata 1–' + dL + ' ' + BL[cm] + ' (batang pudar).',
      qin, qout,
      onIn: (ev) => this.setState({ qin: parseInt(ev.target.value, 10) }),
      onOut: (ev) => this.setState({ qout: parseInt(ev.target.value, 10) }),
      presets: [mk('ECE', 'out ' + pOut, pIn, pOut), mk('Tahan', 'out = in', pIn, pIn), mk('Ke WLO', 'out ' + reqQ, pIn, reqQ)],
      m: { span: ND ? nxS + '–31 Des' : 'selesai', nd: ND, el0: fx(EL0, 3), vx: (mxx(doy(L[0])) + 1).toFixed(1), pR: pR2, pE: pE2, path: p,
           x0: '1 ' + BL[m0], x1: '1 ' + BL[cm], x1x: mxx(doy(yr + '-' + String(cm + 1).padStart(2, '0') + '-01')).toFixed(1),
           el: fx(el, 3), elC: el < WLO ? '#B42318' : '#2E7D4F', gap: ((el - WLO) >= 0 ? '+' : '−') + fx(Math.abs(el - WLO) * 100, 1) + ' cm terhadap WLO',
           mon: ['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'][cm], gwh: fx(gwh, 1), pct: fx(pct, 0), tgt: fx(tgt, 0), pctC: pct >= 95 ? '#2E7D4F' : '#B42318' },
      K: { ece: fx(totE, 0), eceM: fx(totE / 12, 1), rLbl: cm ? 'Jan–' + BL[cm - 1] : BL[0], real: fx(cm ? rDone : (N.prod[0] || {}).real, 1), rSub: cm ? fx(pDone ? rDone / pDone * 100 : null, 1) + '% dari ECE Jan–' + BL[cm - 1] + ' ' + fx(pDone, 0) : 'bulan berjalan',
           inR: fx(inR, 1), inP: fx(inP, 1), scl: N.sc.toLowerCase(), y0: String(Y - 1), dS: fx(dSy, 0), dSs: fx(N.el0, 3) + ' → ' + fx(lastEl, 3) + ' mdpl (rencana)', dSc: dSy != null && dSy < 0 ? '#B42318' : '#2E7D4F' },
      rows,
      T: { ece: fx(totE, 0), real: fx(totR, 1), pc: tp == null ? ch('–', 'na') : ch(fx(tp, 1) + '%', tp >= 95 ? 'ok' : tp >= 80 ? 'warn' : 'bad'), turb: fx(av(N.ece.map((e) => e.turb)), 1), inP: fx(inP, 1), inR: fx(inR, 1), dS: fx(dSy, 1), el: fx(lastEl, 3), dEl: fx(av(N.ece.map((e) => e.dEl)), 2) },
      tNote: '* ' + BL[cm] + ': realisasi 1–' + dL + ' ' + BL[cm] + '; elevasi akhir bulan ' + BL[cm] + ' dan sesudahnya = rencana ECE.'
    };
  }
}'''
